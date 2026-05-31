import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import mercadopago

# ========== CONFIGURACIÓN ==========
# 👇 Reemplaza con el token de tu bot de ventas (de @BotFather)
TELEGRAM_TOKEN = "8934098023:AAHOXwdZGuwg2JAeqsHvQ7771kyrpw90DCY"

# 👇 Reemplaza con tu Access Token de prueba (TEST-...)
MERCADOPAGO_ACCESS_TOKEN = "TEST-463099510600212-053003-47c8d7407350b58d57b719685a1a88a4-3438007418"

# ========== COMANDOS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Bot de Ventas - CryptoArch Agent\n"
        "Usa /precio para ver los planes.\n"
        "Luego /comprar [plan] para pagar."
    )

async def precio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = (
        "📊 Planes de Suscripción (modo prueba):\n"
        "• Mensual   : $9.99 USD\n"
        "• Trimestral: $24.99 USD\n"
        "• Anual     : $79.99 USD\n\n"
        "Para comprar: /comprar mensual (o trimestral, anual)"
    )
    await update.message.reply_text(mensaje)

async def comprar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("Uso: /comprar [plan] (plan = mensual, trimestral, anual).")
        return

    plan = context.args[0].lower()
    precios = {"mensual": 9.99, "trimestral": 24.99, "anual": 79.99}
    if plan not in precios:
        await update.message.reply_text("Plan no válido. Usa: mensual, trimestral o anual.")
        return

    monto = precios[plan]

    sdk = mercadopago.SDK(MERCADOPAGO_ACCESS_TOKEN)

    preferencia_data = {
        "items": [{
            "title": f"Suscripción {plan.capitalize()} - CryptoArch Agent",
            "quantity": 1,
            "currency_id": "USD",
            "unit_price": monto
        }],
        "back_urls": {
            "success": "https://t.me/TU_BOT_DE_VENTAS_USERNAME",
            "failure": "https://t.me/TU_BOT_DE_VENTAS_USERNAME",
            "pending": "https://t.me/TU_BOT_DE_VENTAS_USERNAME"
        },
        "auto_return": "approved",
    }

    resultado = sdk.preference().create(preferencia_data)

    if "response" in resultado and "init_point" in resultado["response"]:
        link_pago = resultado["response"]["init_point"]
        await update.message.reply_text(
            f"✅ Link de pago para plan {plan}:\n{link_pago}\n\n"
            "Después de pagar, recibirás tu clave de activación automáticamente.\n"
            "*(Modo prueba: usa tarjeta 5031 7557 3453 0604, venc 11/25, CVV 123)*"
        )
    else:
        await update.message.reply_text("❌ Error al generar el link. Revisa credenciales.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("precio", precio))
    app.add_handler(CommandHandler("comprar", comprar))
    print("🤖 Bot de ventas iniciado...")
    app.run_polling()