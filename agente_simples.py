import os
import sys
from duckduckgo_search import DDGS
import ollama

def buscar_na_web(query):
    """Ferramenta para buscar na web."""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=3)]
        if results:
            return "\n".join([f"{r['title']}: {r['body']}" for r in results])
        return "Nenhuma informação encontrada."
    except Exception as e:
        return f"Erro na busca: {str(e)}"

def agente_ia(pergunta):
    """O agente principal."""
    prompt = f"""
    Você é um agente de IA útil. Pergunta: "{pergunta}".
    
    - Se souber a resposta, diga diretamente.
    - Se precisar de info atual, use busca na web.
    - Responda em português, claro e curto.
    """
    
    try:
        response = ollama.chat(
            model='phi3',  # Modelo leve e rápido
            messages=[
                {"role": "system", "content": "Você é um agente inteligente."},
                {"role": "user", "content": prompt}
            ]
        )
        
        raciocinio = response['message']['content']
        print("Raciocínio interno:", raciocinio)
        
        if "buscar" in raciocinio.lower() or "pesquisar" in raciocinio.lower() or "?" in pergunta:
            info_busca = buscar_na_web(pergunta)
            prompt_final = f"{prompt}\nBusca: {info_busca}\nResponda agora."
            
            response_final = ollama.chat(
                model='phi3',
                messages=[
                    {"role": "system", "content": "Você é um agente inteligente."},
                    {"role": "user", "content": prompt_final}
                ]
            )
            return response_final['message']['content']
        else:
            return raciocinio
    except Exception as e:
        return f"Erro: {str(e)}. Certifique-se de que 'ollama serve' está rodando em outro terminal."

if __name__ == "__main__":
    print("Testando conexão com Ollama...")
    try:
        test_response = ollama.chat(
            model='phi3',
            messages=[{"role": "user", "content": "Diga 'OK'."}]
        )
        print("Ollama OK! Resposta de teste:", test_response['message']['content'])
    except Exception as e:
        print("Erro no Ollama:", str(e))
        print("Dica: Abra outro terminal e rode 'ollama serve'.")
        sys.exit(1)
    
    while True:
        pergunta = input("\nDigite sua pergunta (ou 'sair' para parar): ")
        if pergunta.lower() == 'sair':
            print("Agente encerrado. Até logo!")
            break
        resposta = agente_ia(pergunta)
        print("\nResposta do Agente:\n", resposta)