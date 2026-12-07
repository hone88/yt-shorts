const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
 const p = await b.newPage({ viewport: { width: 360, height: 640 } }); p.on('pageerror', e => console.log('E', e.message));
 await p.goto('http://localhost:8124/itadaki.html?w=360'); await p.waitForFunction('window.ready');
 console.log(await p.evaluate(process.argv[2])); await b.close(); })();
