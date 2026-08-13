const express = require('express');
const { chromium } = require('playwright-core');
const path = require('path');
const os = require('os');

const app = express();
app.use(express.json());

// Función de utilidad para esperar un tiempo aleatorio
const sleep = (min, max) => new Promise(resolve => setTimeout(resolve, Math.random() * (max - min) + min));

app.post('/enviar-mensaje', async (req, res) => {
  const { url, mensaje } = req.body;

  if (!url || !mensaje) {
    return res.status(400).json({ error: 'Faltan parámetros requeridos: "url" y/o "mensaje".' });
  }

  // Ruta por defecto del perfil de usuario de Google Chrome en macOS
  const userDataDir = path.join(os.homedir(), 'Library', 'Application Support', 'Google', 'Chrome');

  let context;
  let page;

  try {
    console.log(`Iniciando automatización para: ${url}`);

    // IMPORTANTE: Para conectar con el contexto persistente, Google Chrome debe estar CERRADO completamente.
    // De lo contrario, saltará un error de bloqueo de directorio.
    context = await chromium.launchPersistentContext(userDataDir, {
      headless: false, // Queremos ver el navegador
      channel: 'chrome', // Le decimos a Playwright que use la instalación local de Google Chrome
      args: ['--profile-directory=Default'], // Cambia a "Profile 1", "Profile 2" si usas un perfil diferente
    });

    page = await context.newPage();

    // 1. Navegar a la URL
    await page.goto(url, { waitUntil: 'domcontentloaded' });

    // 2. Esperar de forma aleatoria (entre 2 y 4 segundos)
    await sleep(2000, 4000);

    // 3. Localizar el botón de "Mensaje" y hacer clic
    // Nota: Los selectores en LinkedIn pueden variar. Aquí cubrimos variaciones en inglés y español.
    const btnMensaje = page.locator('button[aria-label^="Enviar mensaje"], button[aria-label^="Send a message"], button:has-text("Mensaje"), button:has-text("Message")').first();
    await btnMensaje.waitFor({ state: 'visible', timeout: 15000 });
    await btnMensaje.click();

    // 4. Esperar a que el modal del chat se abra
    await sleep(2000, 3500);

    // 5. Escribir el mensaje en el área de texto
    const cajaTexto = page.locator('div[role="textbox"][aria-label*="mensaje"], div[role="textbox"][aria-label*="message"]').first();
    await cajaTexto.waitFor({ state: 'visible', timeout: 10000 });
    await cajaTexto.fill(mensaje);

    // Esperar un momento humano antes de enviar
    await sleep(1000, 2500);

    // 6. Hacer clic en enviar
    const btnEnviar = page.locator('button[type="submit"], button:has-text("Enviar"), button:has-text("Send")').first();
    await btnEnviar.waitFor({ state: 'visible', timeout: 5000 });
    await btnEnviar.click();

    // Esperar a que el mensaje se mande
    await sleep(2000, 3000);

    // 7. Cerrar la pestaña y el contexto
    await page.close();
    await context.close();

    console.log('Mensaje enviado con éxito.');
    return res.status(200).json({ success: true, message: 'Mensaje enviado exitosamente.' });

  } catch (error) {
    console.error('Error durante la ejecución del script:', error);

    // Cierre seguro de recursos en caso de error
    if (page && !page.isClosed()) await page.close();
    if (context) await context.close();

    return res.status(500).json({ error: error.message || 'Error interno procesando la automatización.' });
  }
});

const PORT = 3000;
app.listen(PORT, () => {
  console.log(`Servidor de automatización activo en http://localhost:${PORT}`);
  console.log('Esperando peticiones POST en /enviar-mensaje ...');
});