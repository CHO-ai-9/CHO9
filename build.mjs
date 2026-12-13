// 단독 HTML 원본을 유지하고 배포본에서 스타일·스크립트·이미지를 분리한다.
import {readFileSync, writeFileSync, mkdirSync, readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
const files = new Map();
for (const name of ['index','prompt-system']) {
  let html=readFileSync(name+'.html','utf8');
  if(name==='index'){
    const config=JSON.parse(html.match(/const CONFIG=(.*);/)[1]);
    if(config.documents.some(d=>d.visibility!=='public')) throw Error('비공개 자료 포함');
  }
  html=html.replace(/data:image\/png;base64,([A-Za-z0-9+/=]+)/g,(_,raw)=>{
    const bytes=Buffer.from(raw,'base64');
    const path=createHash('sha256').update(bytes).digest('hex').slice(0,16)+'.png';
    files.set(path,bytes);
    return path;
  });
  for(const [tag,ext] of [['style','css'],['script','js']]){
    const path=name+'.'+ext;
    html=html.replace(new RegExp('<'+tag+'>([\\s\\S]*?)</'+tag+'>'),(_,body)=>{
      files.set(path,body);
      return ext==='css'?'<link rel="stylesheet" href="'+path+'">':'<script src="'+path+'"></script>';
    });
  }
  files.set(name+'.html',html);
}
mkdirSync('dist',{recursive:true});
if(readdirSync('dist').some(f=>!files.has(f)))throw Error('출력 폴더에 미승인 파일이 있습니다');
for(const [path,data] of files)writeFileSync('dist/'+path,data);
