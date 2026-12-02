import os
import ast
import time
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from usuarios.models import Cliente
from .models import Pergunta, ContextRag
from django.http import JsonResponse, StreamingHttpResponse
from .agents import JuriAi, SecretariaAI
from typing import Iterator
from agno.agent import RunOutputEvent, RunEvent
from .models import AnaliseJurisprudencia, Documentos
from agno.agent import RunOutput
from .wrapper_evolution_api import SendMessage
from usuarios.models import Documentos
from ia.agent_langchain import JurisprudenciaAI
from django.contrib import messages
from django.contrib.messages import constants


@csrf_exempt
def chat(request, id):
    cliente = Cliente.objects.get(id=id)
    if request.method == 'GET':
        return render(request, 'chat.html', {'cliente': cliente})
    elif request.method == 'POST':
        pergunta = request.POST.get('pergunta')
        pergunta_model = Pergunta(pergunta=pergunta, cliente=cliente)
        pergunta_model.save()
        return JsonResponse({'id': pergunta_model.id})

@csrf_exempt
def stream_resposta(request):
    id_pergunta = request.POST.get('id_pergunta')
    pergunta = get_object_or_404(Pergunta, id=id_pergunta)

    def gerar_resposta():
        agent = JuriAi.build_agent()
        stream: Iterator[RunOutputEvent] = agent.run(pergunta.pergunta, stream=True, stream_events=True)
        for chunk in stream:
            if chunk.event == RunEvent.run_content:
                yield str(chunk.content)
            if chunk.event == RunEvent.tool_call_completed:
                context = ContextRag(content=chunk.tool.result, tool_name=chunk.tool.tool_name, tool_args=chunk.tool.tool_args, pergunta=pergunta)
                context.save()

    response = StreamingHttpResponse(
        gerar_resposta(),
        content_type='text/plain; charset=utf-8'
    )
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'

    return response

def ver_referencias(request, id):
    pergunta = get_object_or_404(Pergunta, id=id)
    contextos = ContextRag.objects.filter(pergunta=pergunta)
    return render(request, 'ver_referencias.html', {
        'pergunta': pergunta,
        'contextos': contextos
    })

def analise_jurisprudencia(request, id):
    documento = get_object_or_404(Documentos, id=id)
    analise = AnaliseJurisprudencia.objects.filter(documento=documento).first()
    
    if analise:
        campos = ['erros_coerencia', 'riscos_juridicos', 'problemas_formatacao', 'red_flags']
        
        for campo in campos:
            valor_atual = getattr(analise, campo, [])
            
            # Se a base de dados guardou como uma lista de textos: ["{'erro': '...'}", ...]
            if isinstance(valor_atual, list):
                lista_convertida = []
                for item in valor_atual:
                    if isinstance(item, str):
                        try:
                            # ast.literal_eval lê o texto e transforma-o em código Python (Dicionário)
                            item_convertido = ast.literal_eval(item)
                            lista_convertida.append(item_convertido)
                        except:
                            lista_convertida.append(item)
                    else:
                        lista_convertida.append(item)
                setattr(analise, campo, lista_convertida)
                
            # Se a base de dados guardou tudo num bloco único de texto: "[{'erro': '...'}, ...]"
            elif isinstance(valor_atual, str):
                try:
                    lista_convertida = ast.literal_eval(valor_atual)
                    setattr(analise, campo, lista_convertida)
                except:
                    pass

    return render(request, 'analise_jurisprudencia.html', {
        'documento': documento,
        'analise': analise
    })

def processar_analise(request, id):
    if request.method != 'POST':
        messages.add_message(request, constants.ERROR, 'Método não permitido.')
        return redirect('analise_jurisprudencia', id=id)
    
    try:
        documento = get_object_or_404(Documentos, id=id)
        start_time = time.time()
        
        agent = JurisprudenciaAI()
        response = agent.run(documento.content)
        
        processing_time = int(time.time() - start_time)
        
        indice = response.indice_risco
        if indice <= 30:
            classificacao = "Baixo"
        elif indice <= 60:
            classificacao = "Médio"
        elif indice <= 80:
            classificacao = "Alto"
        else:
            classificacao = "Crítico"
        
        analise, created = AnaliseJurisprudencia.objects.update_or_create(
            documento=documento,
            defaults={
                'indice_risco': indice,
                'classificacao': classificacao,
                'erros_coerencia': response.erros_coerencia,
                'riscos_juridicos': response.riscos_juridicos,
                'problemas_formatacao': response.problemas_formatacao,
                'red_flags': response.red_flags,
                'tempo_processamento': processing_time
            }
        )
        
        if created:
            messages.add_message(request, constants.SUCCESS, 'Análise realizada e salva com sucesso!')
        else:
            messages.add_message(request, constants.SUCCESS, 'Análise atualizada com sucesso!')
        
        return redirect('analise_jurisprudencia', id=id)
    except Exception as e:
        messages.add_message(request, constants.ERROR, f'Erro ao processar análise: {str(e)}')
        return redirect('analise_jurisprudencia', id=id)
    
import json

def _resposta_com_erro(texto) -> bool:
    """O Agno pode devolver erros da API (como cota excedida) como texto."""
    if not isinstance(texto, str) or not texto.strip():
        return True
    return texto.lstrip().startswith('{') and '"error"' in texto[:60]


@csrf_exempt
@require_POST

def webhook_whatsapp(request):
    try:
        data = json.loads(request.body)
        dados = data.get('data', {})
        chave = dados.get('key', {})
        if chave.get('fromMe'):  # ignora mensagens enviadas pelo próprio bot
            return JsonResponse({'response': 'ignorado'})
        phone = chave.get('remoteJid', '').split('@')[0]
        mensagem = dados.get('message', {})
        texto_recebido = (
            mensagem.get('conversation')
            or mensagem.get('extendedTextMessage', {}).get('text')
        )
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'erro': 'Payload inválido.'}, status=400)

    if not phone or not texto_recebido:
        return JsonResponse({'erro': 'Mensagem sem texto.'}, status=400)

    try:
        agent = SecretariaAI.build_agent(session_id=phone)
        response: RunOutput = agent.run(texto_recebido)
        texto = response.content
    except Exception as e:
        print(f"Erro no agente: {e}")
        texto = None

    if _resposta_com_erro(texto):
        print(f"Resposta inválida do agente: {str(texto)[:200]}")
        texto = "Desculpe, estou com instabilidade no momento. Tente novamente em alguns minutos."

    # Só envia ao WhatsApp se a Evolution API estiver configurada no .env
    enviado = False
    instancia = os.environ.get("EVOLUTION_INSTANCE", "")
    if (os.environ.get("EVOLUTION_BASE_URL")
            and os.environ.get("EVOLUTION_API_KEY")
            and instancia):
        try:
            SendMessage().send_message(
                instancia,
                {'number': phone, 'textMessage': {'text': texto}},
            )
            enviado = True
        except Exception as e:
            print(f"Erro ao enviar pelo WhatsApp: {e}")

    return JsonResponse({'response': texto, 'enviado_whatsapp': enviado})