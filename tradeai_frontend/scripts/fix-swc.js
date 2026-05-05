const fs = require('fs');
const path = require('path');

const swcPath = path.resolve(__dirname, '..', 'node_modules', '@swc', 'helpers');
const esmPath = path.join(swcPath, 'esm');
const underscorePath = path.join(swcPath, '_');

if (fs.existsSync(esmPath)) {
    console.log('Building physical compatibility layer...');
    
    if (!fs.existsSync(underscorePath)) {
        fs.mkdirSync(underscorePath, { recursive: true });
    }

    const files = fs.readdirSync(esmPath);
    files.forEach(file => {
        if (!file.endsWith('.js') && !file.endsWith('.mjs')) return;

        const srcFile = path.join(esmPath, file);
        const name = file.replace(/\.(m?)js$/, '');
        
        // 1. Create a folder for extensionless resolution (e.g. _/_class_private_field_init)
        const helperDir = path.join(underscorePath, name);
        if (!fs.existsSync(helperDir)) fs.mkdirSync(helperDir, { recursive: true });
        
        // 2. Put the code directly as index.js so it's globally found
        fs.copyFileSync(srcFile, path.join(helperDir, 'index.js'));
        
        // 3. Keep a copy with extension for strict loaders
        fs.copyFileSync(srcFile, path.join(underscorePath, `${name}.js`));
        fs.copyFileSync(srcFile, path.join(underscorePath, `${name}.mjs`));
    });
    
    // 4. Fix package.json to be "Legacy" friendly
    const pkgPath = path.join(swcPath, 'package.json');
    const pkg = JSON.parse(fs.readFileSync(pkgPath, 'utf8'));
    delete pkg.exports; // Remove restrictive exports
    pkg.main = "esm/index.js";
    fs.writeFileSync(pkgPath, JSON.stringify(pkg, null, 2));
    
    console.log('Physical compatibility bridge SUCCESSFUL.');
} else {
    console.error('Error: swc/helpers/esm not found. Re-run npm install.');
}
