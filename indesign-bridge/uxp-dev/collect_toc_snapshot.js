/* Read-only DOM capture. Load in a native InDesign UXP context, then call explicitly.
   Writes only a new JSON artifact in the plugin's private data folder. No save/export/recompose. */
async function collectTocSnapshot(config) {
 const positive = n => Number.isInteger(n) && n > 0;
 if (!config || !positive(config.document_id) || typeof config.expected_name !== 'string' || !config.expected_name)
  throw Error('Provide an exact document_id and expected_name');
 for (const key of ['toc_pages', 'toc_story_ids'])
  if (!Array.isArray(config[key]) || !config[key].length || !config[key].every(positive))
   throw Error(key + ' must contain positive native identifiers/physical pages');
 const d = require('indesign').app.documents.itemByID(config.document_id);
 if (!d || !d.isValid || d.name !== config.expected_name) throw Error('Document identity mismatch');
 if (d.pages.length > 2000 || config.toc_pages.some(n => n > d.pages.length)) throw Error('Page range exceeds capture limits');
 const tocPages = new Set(config.toc_pages), tocIds = new Set(config.toc_story_ids);
 const data = {schema_version: 1, document: d.name, document_id: d.id,
  captured_at_utc: new Date().toISOString(), modifiedBefore: d.modified,
  toc_physical_pages: [...tocPages].sort((a,b) => a-b), pages: [], tocStories: []};
 const selected = new Map(); let frameCount = 0, totalChars = 0;
 for (let i = 0; i < d.pages.length; i++) {
  const p = d.pages.item(i), page = {physical: i+1, label: p.name, frames: []};
  for (let j = 0; j < p.textFrames.length; j++) {
   if (++frameCount > 10000) throw Error('Frame count exceeds capture limit');
   const f = p.textFrames.item(j), s = f.parentStory;
   const raw = f.contents;
   // A single automatic folio can be a native enumeration rather than a string.
   if (typeof raw !== 'string' || !raw.length) continue;
   totalChars += raw.length;
   if (totalChars > 5000000) throw Error('Text exceeds capture limit');
   const start = f.insertionPoints.item(0).index, end = f.insertionPoints.lastItem().index;
   const before = start > 0 ? s.characters.item(start-1).contents : '\r';
   const last = end > start ? s.characters.item(end-1).contents : '\r';
   const frame = {id: f.id, story: s.id, text: raw, start, end,
    starts_mid_paragraph: start > 0 && before !== '\r',
    ends_mid_paragraph: end < s.characters.length && last !== '\r'};
   page.frames.push(frame);
   if (tocPages.has(i+1) && tocIds.has(s.id)) {
    if (!selected.has(s.id)) selected.set(s.id, []);
    selected.get(s.id).push(frame);
   }
  }
  data.pages.push(page);
 }
 for (const id of tocIds) {
  const frames = selected.get(id);
  if (!frames || !frames.length) throw Error('TOC story not present on specified pages: ' + id);
  frames.sort((a,b) => a.start-b.start);
  if (frames[0].starts_mid_paragraph || frames[frames.length-1].ends_mid_paragraph)
   throw Error('TOC scope cuts through a paragraph; expand the selected pages');
  for (let i = 1; i < frames.length; i++)
   if (frames[i-1].end !== frames[i].start) throw Error('TOC capture has a story gap');
  data.tocStories.push({id, text: frames.map(f => f.text).join('')});
 }
 data.modifiedAfter = d.modified;
 const folder = await require('uxp').storage.localFileSystem.getDataFolder();
 const file = await folder.createFile('toc-snapshot-' + Date.now() + '.json', {overwrite: false});
 await file.write(JSON.stringify(data));
 return {path: file.nativePath, pages: data.pages.length, toc_stories: data.tocStories.length,
  modified_before: data.modifiedBefore, modified_after: data.modifiedAfter,
  scope: 'Normal document-page text frames only; not a complete structure/preflight audit'};
}
if (typeof module !== 'undefined') module.exports = {collectTocSnapshot};
