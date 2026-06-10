const http = require('http');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const PORT = 5000;

const server = http.createServer((req, res) => {
  // CORS Headers
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.writeHead(200);
    res.end();
    return;
  }

  // Parse URL
  const parsedUrl = new URL(req.url, `http://${req.headers.host}`);
  const pathname = parsedUrl.pathname;

  if (pathname === '/' || pathname === '/index.html') {
    fs.readFile(path.join(__dirname, 'jarvis.html'), 'utf8', (err, data) => {
      if (err) {
        res.writeHead(500, { 'Content-Type': 'text/plain' });
        res.end('Error loading jarvis.html');
      } else {
        res.writeHead(200, { 'Content-Type': 'text/html' });
        res.end(data);
      }
    });
  } else if (pathname === '/api/open') {
    const appName = parsedUrl.searchParams.get('app');
    if (!appName) {
      res.writeHead(400, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'No app name provided' }));
      return;
    }

    const cleanApp = appName.toLowerCase().trim();
    let command = '';

    // Map keywords to specific Windows executable names/commands
    switch (cleanApp) {
      case 'notepad':
        command = 'notepad.exe';
        break;
      case 'calc':
      case 'calculator':
        command = 'calc.exe';
        break;
      case 'paint':
      case 'mspaint':
        command = 'mspaint.exe';
        break;
      case 'explorer':
      case 'files':
      case 'folder':
        command = 'explorer.exe';
        break;
      case 'taskmgr':
      case 'task manager':
        command = 'taskmgr.exe';
        break;
      case 'cmd':
      case 'command prompt':
      case 'terminal':
        command = 'cmd.exe /c start';
        break;
      case 'chrome':
      case 'browser':
        command = 'start chrome';
        break;
      case 'edge':
      case 'msedge':
        command = 'start msedge';
        break;
      case 'code':
      case 'vscode':
      case 'vs code':
        command = 'code';
        break;
      case 'word':
      case 'winword':
        command = 'start winword';
        break;
      case 'excel':
        command = 'start excel';
        break;
      case 'powerpoint':
      case 'powerpnt':
        command = 'start powerpnt';
        break;
      default:
        // Safe check to prevent execution of malicious commands
        if (/^[a-zA-Z0-9_\-\s]+$/.test(cleanApp)) {
          command = `start "" "${cleanApp}"`;
        } else {
          res.writeHead(400, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ error: 'Invalid app name characters' }));
          return;
        }
    }

    console.log(`[Jarvis Server] Executing command: ${command}`);
    exec(command, (error) => {
      if (error) {
        console.error(`[Jarvis Server] Failed to launch ${cleanApp}:`, error);
        res.writeHead(500, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: `Failed to launch ${cleanApp}`, details: error.message }));
      } else {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ success: true, message: `Successfully launched ${cleanApp}` }));
      }
    });
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' });
    res.end('Not Found');
  }
});

server.listen(PORT, () => {
  console.log(`[Jarvis Server] Online and running at http://localhost:${PORT}`);
});
