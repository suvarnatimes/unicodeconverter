const { app, BrowserWindow } = require('electron');
const path = require('path');
const fs = require('fs');

function createWindow() {
  const bundledIcon = path.join(__dirname, 'www', 'icon-512.png');
  const devIcon = path.join(__dirname, '..', 'web', 'icon-512.png');
  const win = new BrowserWindow({
    width: 1200,
    height: 820,
    minWidth: 380,
    minHeight: 600,
    title: 'AltarVision — Telugu Unicode to NonUnicode Converter',
    icon: fs.existsSync(bundledIcon) ? bundledIcon : devIcon,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false
    }
  });
  win.setMenuBarVisibility(false);
  const bundledHtml = path.join(__dirname, 'www', 'index.html');
  const devHtml = path.join(__dirname, '..', 'web', 'index.html');
  win.loadFile(fs.existsSync(bundledHtml) ? bundledHtml : devHtml);
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) createWindow();
});
