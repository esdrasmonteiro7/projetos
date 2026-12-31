const {chromium}=require('playwright');const fs=require('fs');
const S=''+(process.env.BASE||'..')+'/';
const J=JSON.parse(fs.readFileSync(S+'npm/svg/package/icons.json'));
const want={moto:'motorcycle',light:'vertical-traffic-light',hosp:'hospital',house:'house',house2:'derelict-house',rock:'rock',chicken:'poultry-leg',sun:'sun',moon:'crescent-moon',scales:'balance-scale',car:'automobile',police:'police-officer',door:'door',warn:'warning',skull:'skull',money:'money-bag',chart:'chart-increasing',taxi:'taxi',trophy:'trophy',pin:'round-pushpin',mic:'studio-microphone',siren:'police-car-light',clock:'hourglass-not-done',plate:'fork-and-knife-with-plate',barrier:'construction',memo:'memo',stop:'stop-sign',bulb:'light-bulb',nurse:'stethoscope',building:'classical-building',x:'cross-mark',question:'red-question-mark',speech:'speech-balloon',family:'family',star:'star',scroll:'scroll',check:'check-mark-button',collision:'collision',broken:'broken-heart',badge:'identification-card'};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:768,height:768}});
for(const [k,n] of Object.entries(want)){let i=J.icons[n];let al=J.aliases&&J.aliases[n];if(!i&&al)i=J.icons[al.parent];if(!i){console.log('falta',k,n);continue}
const w=i.width||J.width||32,h=i.height||J.height||32;
await p.setContent(`<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="768" height="768" viewBox="0 0 ${w} ${h}">${i.body}</svg>`);
await p.screenshot({path:S+'stage/a/i_'+k+'.png',omitBackground:true});}
await b.close()})();
