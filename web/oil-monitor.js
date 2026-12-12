// Shared in the monitoring page, with the same search, month controls and export.
const OilMonitor={
 rows(item){return item.records.filter(r=>r.date.slice(0,7)>=$('start').value&&r.date.slice(0,7)<=$('end').value&&(!$('oil-layer').value||r.layer===$('oil-layer').value))},
 matches(item){return (!$('oil-brand').value||item.brand===$('oil-brand').value)&&(!$('oil-layer').value||item.records.some(r=>r.layer===$('oil-layer').value))},
 range(r){return r.price_low===r.price_high?fmt(r.price_low):fmt(r.price_low)+'～'+fmt(r.price_high)},
 chart(rows){
  if(!rows.length)return '<p class="empty">此區間尚未查得報價。</p>';
  const w=620,h=250,L=66,R=20,T=35,B=48,lo=Date.parse($('start').value+'-01'),end=$('end').value.split('-').map(Number),hi=Date.UTC(end[0],end[1],0)+86400000;
  const top=Math.ceil(Math.max(...rows.map(r=>r.price_high))*1.15/100)*100,x=r=>L+(Date.parse(r.date_precision==='month'?r.date+'-15':r.date)-lo)/(hi-lo)*(w-L-R),y=v=>h-B-v/top*(h-T-B);
  let svg=`<svg class="oil-chart" viewBox="0 0 ${w} ${h}" style="width:100%;display:block" role="img" aria-label="18公升沙拉油具日期報價圖"><text x="${L}" y="19">元／18L桶 · 僅觀測點</text>`;
  for(let i=0;i<=4;i++){let v=top*i/4;svg+=`<line x1="${L}" x2="${w-R}" y1="${y(v)}" y2="${y(v)}" stroke="#dce5ed"/><text x="${L-8}" y="${y(v)+5}" text-anchor="end">${v.toFixed(0)}</text>`}
  for(let i=0;i<4;i++){const t=lo+(hi-lo)*i/3;svg+=`<text x="${L+(w-L-R)*i/3}" y="${h-18}" text-anchor="middle">${new Date(t).toISOString().slice(0,7)}</text>`}
  rows.forEach(r=>{const xx=x(r),a=y(r.price_low),b=y(r.price_high),color=r.layer==='通路標價'?'#1263bd':r.layer==='出廠行情'?'#8a521b':'#087963';svg+=`<g><title>${esc(r.date+' '+r.date_basis+' '+r.layer+' '+OilMonitor.range(r)+'元 '+r.seller)}</title><line x1="${xx}" x2="${xx}" y1="${a}" y2="${b}" stroke="${color}" stroke-width="3"/><circle cx="${xx}" cy="${(a+b)/2}" r="4.5" fill="${color}"/></g>`});
  return svg+'</svg><p class="muted">藍：通路標價；綠：進貨／訪查／報導；棕：出廠行情。不同來源不連線、不填補缺月。</p>';
 },
 card(item){
  const rows=OilMonitor.rows(item).sort((a,b)=>b.date.localeCompare(a.date)),last=rows[0],gap=DATA.oil.gaps.find(g=>g.brand===item.brand),prices=rows.flatMap(r=>[r.price_low,r.price_high]);
  return `<article class="card" data-id="${esc(item.id)}"><div class="cardhead"><div><h3>${esc(item.name)}</h3><span class="muted">廠牌／交易層級／原始來源分列</span></div><span class="tag">${last?esc(last.layer):'待補報價'}</span></div><div class="metrics"><span>區間末次報價<b>${last?OilMonitor.range(last):'—'}</b></span><span>單位<b style="font-size:1rem">元／18L桶</b></span></div>${last?`<p>${esc(last.date)} · ${esc(last.date_basis)}<br>${esc(last.seller)} <a href="${esc(last.source_url)}" target="_blank" rel="noopener noreferrer">查來源</a></p>`:`<p>${esc(gap?.reason||'所選條件無資料')}</p>`}${OilMonitor.chart(rows)}${rows.length?`<p class="muted">區間最高 ${fmt(Math.max(...prices))} · 最低 ${fmt(Math.min(...prices))} 元／桶。不同日期及通路，只作紀錄範圍。</p>`:''}<div class="bar">歷史紀錄不完整；頁面觀測日不是價格生效日。18公斤、耐炸油及不同層級不混算價差；庫存、稅額及運費依原來源核對。</div><details><summary>查看 ${rows.length} 筆報價、日期與來源</summary><div class="scroll"><table><thead><tr><th>報價日期／性質</th><th>元／18L桶</th><th>元／公升</th><th>交易層級</th><th>通路／來源</th><th>條件</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(r.date)}<br>${esc(r.date_basis)}<br>報導：${esc(r.published_at||'未載')}<br>觀測：${esc(r.observed_at?.slice(0,10)||'未載')}</td><td>${OilMonitor.range(r)}</td><td>${fmt(r.price_low/18)}～${fmt(r.price_high/18)}</td><td>${esc(r.layer)}</td><td class="wrap">${esc(r.seller)}<br><a href="${esc(r.source_url)}" target="_blank" rel="noopener noreferrer">${esc(r.source_title)}</a></td><td class="wrap">${esc(r.note)}</td></tr>`).join('')}</tbody></table></div></details></article>`;
 },
 csvRows(item){return OilMonitor.rows(item).map(r=>[
  item.name,r.seller,r.source_title+' '+r.source_url,r.date.slice(0,7),item.unit,'—','—',OilMonitor.range(r),'未配對','尚未判定','—','—',0,'價格參考',r.note,r.layer+'；'+r.date_basis,DATA.policy.version,DATA.oil.reviewed_at||DATA.oil.researched_on,r.evidence_sha256||'',
  r.date,r.date_basis,r.price_low,r.price_high,r.litres,r.published_at||'',r.observed_at||'',r.source_url]);},
 init(){
  const oil=DATA.oil;if(!oil){$('oil-status').hidden=true;return}
  $('oil-status').hidden=false;
  const errors=oil.merchant_check?.errors||[];
  $('oil-status').innerHTML=`<strong>沙拉油已整合</strong> · 每週五 14:00 更新福壽、聯福、大成通路標價。<br>最近檢查：${esc(oil.merchant_check?.checked_at||'未檢查')}；歷史研究日：${esc(oil.researched_on)}。歷史缺月尚待補齊。${errors.length?'<br>部分來源失敗，沿用原日期：'+errors.map(e=>esc(e.brand+' '+e.reason)).join('；'):''}`;
  const options=(values,label)=>'<option value="">'+label+'</option>'+values.map(v=>'<option value="'+esc(v)+'">'+esc(v)+'</option>').join('');
  const b=$('oil-brand').value,l=$('oil-layer').value;$('oil-brand').innerHTML=options(oil.brands,'全部廠牌');$('oil-layer').innerHTML=options([...new Set(oil.records.map(r=>r.layer))],'全部層級');$('oil-brand').value=b;$('oil-layer').value=l;
 }
};
