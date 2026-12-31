// node capa.mjs out.jpg -> cover: the film's own frame of "Culto da Virada", without motion
import {execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const d=path.dirname(new URL(import.meta.url).pathname),t=process.env.T||'20.7',o=path.resolve(process.argv[2]);fs.rmSync(d+'/st/capa',{recursive:true,force:true});
execFileSync('node',[d+'/shot.mjs','still',d+'/st/capa',t],{env:{...process.env,Q:'&capa='+(process.env.PF||'00046')}});fs.copyFileSync(d+'/st/capa/'+fs.readdirSync(d+'/st/capa')[0],o);
