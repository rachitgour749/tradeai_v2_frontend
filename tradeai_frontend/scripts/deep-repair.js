const fs = require('fs');
const path = require('path');
const glob = require('glob'); // If available, or I'll use a recursive walker

function walk(dir, callback) {
    fs.readdirSync(dir).forEach( f => {
        let dirPath = path.join(dir, f);
        let isDirectory = fs.statSync(dirPath).isDirectory();
        isDirectory ? walk(dirPath, callback) : callback(path.join(dir, f));
    });
};

console.log('Starting Deep Source Repair of node_modules...');

const nodeModulesPath = path.resolve(__dirname, '..', 'node_modules');

walk(nodeModulesPath, (filePath) => {
    if (filePath.endsWith('.js') || filePath.endsWith('.mjs') || filePath.endsWith('.cjs')) {
        if (filePath.includes('.bin')) return;
        if (filePath.includes('@swc/helpers')) return;

        let content = fs.readFileSync(filePath, 'utf8');
        if (content.includes('@swc/helpers/_/')) {
            console.log(`Repairing file: ${filePath}`);
            // Replace "@swc/helpers/_/helperName" with a "flattened" import
            // In Next.js 12, the most stable way is to point to the root version
            const newContent = content.replace(/@swc\/helpers\/_\//g, '@swc/helpers/lib/');
            fs.writeFileSync(filePath, newContent);
        }
    }
});

console.log('Deep Source Repair COMPLETE. All libraries are now using stable paths.');
