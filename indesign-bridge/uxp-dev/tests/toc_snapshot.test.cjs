/* Synthetic native DOM mocks; does not control InDesign or contain manuscript text. */
const fs = require('fs'), vm = require('vm'), assert = require('assert/strict'), path = require('path');
const source = fs.readFileSync(path.join(__dirname, '../collect_toc_snapshot.js'), 'utf8');
function fixture() {
 const writes = [];
 function frame(id, story, start, end, text) {
  return {id, parentStory: story, contents: text,
   insertionPoints: {item: () => ({index:start}), lastItem: () => ({index:end})}};
 }
 function story(id, text) {return {id, characters: {length:text.length, item:i=>({contents:text[i]})}};}
 const toc = story(9, 'Alpha\t1\r'), body = story(10, 'Alpha\rBody\r');
 const pp = [{name:'i',textFrames:[frame(21,toc,0,8,toc.characters.length ? 'Alpha\t1\r' : '')]},
             {name:'1',textFrames:[frame(22,body,0,11,'Alpha\rBody\r')]}];
 for (const page of pp) page.textFrames.item = i=>page.textFrames[i];
 const d = {id:2,name:'Fixture.indd',isValid:true,modified:true,pages:{length:pp.length,item:i=>pp[i]}};
 const forbidden = () => {throw Error('Unexpected document mutation');};
 d.save=forbidden; d.close=forbidden; d.recompose=forbidden; d.exportFile=forbidden;
 const context = {require(name) {
  if(name==='indesign')return {app:{documents:{itemByID:id=>id===2?d:null}}};
  if(name==='uxp')return {storage:{localFileSystem:{getDataFolder:async()=>({createFile:async(name,options)=>{
   assert.equal(options.overwrite,false);
   return {nativePath:'/mock-private/'+name,write:async text=>writes.push(JSON.parse(text))};
  }})}}};
  throw Error('Unexpected module '+name);
 },module:{exports:{}}};
 vm.createContext(context);vm.runInContext(source,context);
 return {d,pp,toc,writes,collect:context.module.exports.collectTocSnapshot,
  config:{document_id:2,expected_name:'Fixture.indd',toc_pages:[1],toc_story_ids:[9]}};
}
async function run() {
 let f=fixture(); const r=await f.collect(f.config);assert.equal(r.pages,2);assert.equal(f.writes.length,1);
 const saved=f.writes[0];assert.equal(saved.pages[1].label,'1');assert.equal(saved.pages[1].frames[0].starts_mid_paragraph,false);
 assert.equal(saved.tocStories[0].text,'Alpha\t1\r');assert.equal(saved.modifiedBefore,saved.modifiedAfter);
 f=fixture();await assert.rejects(f.collect({...f.config,expected_name:'Other.indd'}));assert.equal(f.writes.length,0);
 f=fixture();await assert.rejects(f.collect({...f.config,toc_pages:[3]}));
 f=fixture();await assert.rejects(f.collect({...f.config,toc_story_ids:[99]}));
 f=fixture();f.pp[0].textFrames[0].insertionPoints.item=()=>({index:1});await assert.rejects(f.collect(f.config));
 f=fixture();f.pp[0].textFrames.push({...f.pp[0].textFrames[0],id:23,insertionPoints:{item:()=>({index:20}),lastItem:()=>({index:28})}});
 await assert.rejects(f.collect(f.config));
 return {passed:6};
}
module.exports=run;
if(require.main===module)run().then(console.log).catch(e=>{console.error(e);process.exitCode=1;});
