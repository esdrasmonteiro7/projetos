import {segmentForeground} from '@imgly/background-removal-node';
import fs from 'fs'; import {pathToFileURL} from 'url';
const f=process.argv[2];
const b=await segmentForeground(pathToFileURL(process.cwd()+'/'+f+'.png').href,{model:'medium',output:{format:'image/png'}});
fs.writeFileSync(f+'_m.png',Buffer.from(await b.arrayBuffer()));
