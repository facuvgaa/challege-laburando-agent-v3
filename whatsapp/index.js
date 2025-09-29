// whatsapp/index.js
const { Client, LocalAuth } = require('whatsapp-web.js');
const fetch = require('node-fetch'); // para llamar a tu chat FastAPI
const qrcode = require('qrcode-terminal');

// Inicializa el cliente con persistencia local
const client = new Client({
    authStrategy: new LocalAuth(), // guarda sesión en .wwebjs_auth
    puppeteer: { 
        headless: true,
        args: [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--disable-accelerated-2d-canvas',
            '--no-first-run',
            '--no-zygote',
            '--disable-gpu'
        ]
    }
});

client.on('qr', (qr) => {
    console.log('🔗 QR Code generado! Escanea con tu WhatsApp:');
    console.log('='.repeat(50));
    qrcode.generate(qr, {small: true});
    console.log('='.repeat(50));
    console.log('📱 Abre WhatsApp > Dispositivos vinculados > Vincular un dispositivo');
    console.log('⏰ Este QR expira en 20 segundos...');
});

client.on('ready', () => {
    console.log('✅ WhatsApp Bot listo!');
});

client.on('message', async msg => {
    console.log('Mensaje recibido:', msg.body);

    try {
        // Llamamos al FastAPI del chat
        const response = await fetch('http://chat:8000/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: msg.body })
        });

        const data = await response.json();
        const reply = data.reply || 'Lo siento, no entendí tu mensaje.';

        // Respondemos en WhatsApp
        await msg.reply(reply);
    } catch (error) {
        console.error('Error al comunicarse con FastAPI:', error);
        await msg.reply('⚠️ Hubo un error procesando tu mensaje.');
    }
});

// Inicializa el cliente
client.initialize();
