import {cp,rm,access} from 'node:fs/promises';
await access('public/questions.json');
await rm('dist',{recursive:true,force:true});
await cp('public','dist',{recursive:true});
console.log('静态网站已生成：dist/，可部署到 GitHub Pages');
