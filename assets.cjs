const fs = require('node:fs')
for (const file of ['index.html','style.css']) fs.copyFileSync(file, 'dist/'+file)
