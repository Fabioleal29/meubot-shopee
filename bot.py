import os
import requests
import re
from dotenv import load_dotenv
import telebot
from telebot import types

# Carregar variáveis de ambiente
load_dotenv()

# Configurações
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
SHOPEE_AFFILIATE_ID = os.getenv('SHOPEE_AFFILIATE_ID')

# Inicializar bot do Telegram
bot = telebot.TeleBot(TELEGRAM_TOKEN)

class ShopeeAffiliateBot:
    def __init__(self, affiliate_id):
        self.affiliate_id = affiliate_id
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def resolver_url_encurtada(self, url_curta):
        """Resolve URLs encurtadas da Shopee"""
        try:
            response = self.session.get(url_curta, allow_redirects=True, timeout=10)
            return response.url
        except Exception as e:
            print(f"Erro ao resolver URL: {e}")
            return url_curta
    
    def gerar_link_afiliado(self, url_original):
        """Gera link com código de afiliado"""
        # Resolver se for URL encurtada
        if 's.shopee.com.br' in url_original:
            url_original = self.resolver_url_encurtada(url_original)
        
        # Verificar se já tem parâmetros de afiliado
        if 'affiliate=' in url_original:
            return url_original
        
        # Adicionar código de afiliado
        if '?' in url_original:
            affiliate_link = f"{url_original}&affiliate={self.affiliate_id}&utm_source=affiliate"
        else:
            affiliate_link = f"{url_original}?affiliate={self.affiliate_id}&utm_source=affiliate"
        
        print(f"Link gerado: {affiliate_link}")
        return affiliate_link
    
    def eh_link_shopee(self, url):
        """Verifica se é um link válido da Shopee"""
        dominios_validos = ['shopee.com.br', 's.shopee.com.br', 'shope.ee']
        return any(dominio in url for dominio in dominios_validos)

# Inicializar o bot da Shopee
bot_shopee = ShopeeAffiliateBot(SHOPEE_AFFILIATE_ID)

# HANDLERS DO TELEGRAM
@bot.message_handler(commands=['start'])
def comando_start(message):
    """Comando /start"""
    mensagem = f"""
👋 Olá {message.from_user.first_name}! 

Sou seu assistente de afiliados da Shopee! 

📎 **Como usar:**
• Me envie qualquer link da Shopee
• Eu gero o link com seu código de afiliado
• Você ganha comissão em todas as vendas!

🔗 **Exemplo:** 
Envie: https://s.shopee.com.br/...
    """
    bot.reply_to(message, mensagem)

@bot.message_handler(commands=['help'])
def comando_help(message):
    """Comando /help"""
    ajuda = """
🆘 **AJUDA - BOT SHOPEE AFILIADO**

📖 **Como funciona:**
1. Envie qualquer link da Shopee (normal ou encurtado)
2. Eu adiciono automaticamente seu código de afiliado
3. Você recebe o link pronto para compartilhar
4. Ganhe comissão em todas as vendas!

🔗 **Links suportados:**
• https://shopee.com.br/...
• https://s.shopee.com.br/...
• https://shope.ee/...

⚡ **Comandos rápidos:**
/start - Iniciar conversa
/help - Esta mensagem de ajuda

❓ **Problemas?**
Verifique se o link é válido da Shopee
    """
    bot.reply_to(message, ajuda)

@bot.message_handler(commands=['info'])
def comando_info(message):
    """Comando /info"""
    info = f"""
📊 **SUAS INFORMAÇÕES**

✅ **Status:** Bot ativo e funcionando
👤 **ID Afiliado:** {SHOPEE_AFFILIATE_ID}
🤖 **Telegram:** ✅ Conectado

💎 **Próximos passos:**
1. Teste enviando um link da Shopee
2. Verifique se as comissões aparecem no painel
3. Compartilhe os links gerados

🎯 **Dica:** Envie links encurtados para ficar mais bonito!
    """
    bot.reply_to(message, info)

@bot.message_handler(func=lambda message: True)
def handle_mensagem(message):
    """Handler para todas as mensagens de texto"""
    texto = message.text
    
    # Verificar se é um link da Shopee
    if bot_shopee.eh_link_shopee(texto):
        processar_link_shopee(message, texto)
    else:
        bot.reply_to(message,
            "🔍 Envie um link válido da Shopee para eu gerar seu link de afiliado!\n\n"
            "💡 Exemplos:\n"
            "• https://shopee.com.br/produto...\n"
            "• https://s.shopee.com.br/...\n"
            "• https://shope.ee/..."
        )

def processar_link_shopee(message, url):
    """Processa um link da Shopee e gera link de afiliado"""
    try:
        # Verificar se é link válido
        if not bot_shopee.eh_link_shopee(url):
            bot.reply_to(message, "❌ Isso não é um link válido da Shopee!")
            return
        
        # Gerar link de afiliado
        link_afiliado = bot_shopee.gerar_link_afiliado(url)
        
        # Mensagem de resposta
        mensagem = f"""
✅ **LINK DE AFILIADO GERADO!**

🔗 **Seu link personalizado:**
{link_afiliado}

📋 **Como usar:**
• Copie o link acima
• Compartilhe onde quiser  
• Todas as compras gerarão comissão para você!

💡 **Dica:** Você pode encurtar este link depois.
        """
        
        bot.reply_to(message, mensagem)
        print(f"Link gerado com sucesso para: {url}")
        
    except Exception as e:
        print(f"Erro ao processar link: {e}")
        bot.reply_to(message, "❌ Erro ao processar o link. Tente novamente.")

def main():
    """Função principal"""
    # Verificar configurações essenciais
    if not TELEGRAM_TOKEN:
        print("❌ ERRO: TELEGRAM_TOKEN não configurado no arquivo .env")
        return
    
    if not SHOPEE_AFFILIATE_ID:
        print("❌ ERRO: SHOPEE_AFFILIATE_ID não configurado no arquivo .env")
        return
    
    print("✅ Configurações verificadas - Iniciando bot...")
    
    try:
        print("=" * 50)
        print("🎉 BOT SHOPEE INICIADO COM SUCESSO!")
        print("🤖 Agora vá no Telegram e:")
        print("   1. Abra seu bot")
        print("   2. Envie /start")
        print("   3. Teste com um link da Shopee")
        print("   4. Use Ctrl+C para parar o bot")
        print("=" * 50)
        
        # Iniciar o bot
        bot.polling(none_stop=True)
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == '__main__':
    main()