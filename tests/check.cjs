const {chromium}=require('playwright'),assert=require('assert'),fs=require('fs')
;(async()=>{let b=await chromium.launch({channel:'chrome'});try{
let p=await b.newPage({viewport:{width:1400,height:980}});p.setDefaultTimeout(4000);let click=s=>p.click('#'+s),fill=(s,v)=>p.fill('#'+s,String(v)),go=s=>p.click('[data-page='+s+']'),txt=s=>p.innerText('#'+s)
let records=[];function log(item,result){records.push({item,result})}
await p.goto('http://127.0.0.1:17961/')
if(process.argv.includes('--screenshots')){
 await p.evaluate(()=>document.fonts.ready)
 await p.screenshot({path:'docs/library.png'})
}
await go('calc');let data=await txt('out');console.log(data.slice(0,375));log('配方默认值',data)
for(let v of ['31.5405','22.02','5.8005','3.72','200'])assert(data.includes(v))
await fill('d01','');assert(await p.isDisabled('#save'));log('空目标',await txt('err'))
await fill('d01','1200');assert((await txt('out')).includes('直接混合不可行'));log('把1200微克当作1200 mg',await txt('out'));console.log((await txt('out')).slice(-170))
await fill('d01','1.2');await fill('d02',120);assert(await p.isDisabled('#save'));log('120% 回收率',await txt('err'))
await fill('d02',80);await fill('bid','CHECK01');await click('storeBatch');await go('results')
await fill('dose',2);await fill('hours',0);await fill('totalM',1.6);await fill('freeM',1.8);await click('commit');log('游离量超过总量',await txt('entryMsg'));assert(!(await txt('logList')).includes('CHECK01'))
await click('example')
if(process.argv.includes('--screenshots')){
 await p.locator('#paper').screenshot({path:'docs/report.png'})
}
assert((await txt('paper')).includes('77.5%'))
assert((await txt('paper')).includes('68.103%'))
await fill('credential','test-session-only');await fill('modelID','mock-chat');await p.check('#consent');await click('runAI');await p.waitForSelector('#draftAI')
let wrong=await p.inputValue('#draftAI');assert((await txt('paper')).includes(wrong));log('预置假结论自动入稿',wrong)
await fill('draftAI','模拟数据中 D-01 和 D-02 的 72 h 保留率分别为 77.5% 和 68.103%。仅凭两个批次，无法区分膜泄漏与回收损失。');assert(!(await txt('paper')).includes(wrong))
log('手动更正',await p.inputValue('#draftAI'))
await p.locator('[data-sel]').first().uncheck();assert(!(await p.isChecked('#attachAI')));log('改变记录选择','旧草稿已退出报告')
fs.writeFileSync('tests/observations.json',JSON.stringify(records,null,2))
}finally{await b.close()}})()
