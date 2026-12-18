// ==UserScript==
// @name         토지이음 고시이력 → 고시문 PDF 바로 열기
// @namespace    https://sunjinup5-dotcom.github.io/yang-dashboard/
// @version      1.4.0
// @description  토지이음 「도시계획 열람」의 관련 고시 정보 표와 「고시별 조서정보」 고시이력 옆에 📕 PDF 버튼을 붙입니다. 누르면 상세 화면·첨부파일을 거치지 않고 고시문 PDF가 새 탭에서 열립니다.
// @match        https://www.eum.go.kr/web/cp/cv/cvUpisDet.jsp*
// @match        https://eum.go.kr/web/cp/cv/cvUpisDet.jsp*
// @match        https://sunjinup5-dotcom.github.io/yang-dashboard/*
// @grant        GM_xmlhttpRequest
// @connect      www.eum.go.kr
// @connect      eum.go.kr
// @connect      www.eum.ne.kr
// @run-at       document-idle
// @downloadURL  https://sunjinup5-dotcom.github.io/yang-dashboard/eum-gosi-pdf.user.js
// @updateURL    https://sunjinup5-dotcom.github.io/yang-dashboard/eum-gosi-pdf.user.js
// ==/UserScript==

/*
  하는 일
  - 토지이음 화면이 직접 하는 일(고시 상세 열기 → 첨부파일 받기)을 버튼 한 번으로 이어서 할 뿐입니다.
  - 양주 대시보드에서는 「설치됨」 표시(html의 data-yangju-userscript)만 남기고 아무것도 하지 않습니다 (대시보드가 처음 세팅 안내를 띄울지 판단하는 데 씀).
  - 대시보드가 「이 필지 고시이력 받아 줘」(yangju-eum-fetch)라고 하면 토지이음 창을 띄우지 않고 뒤에서 토지이음 화면과 똑같이
    물어봐서(도시계획 열람 → 지구 정보 → 고시이력) 그 결과만 대시보드에 돌려줍니다. 공개 정보이고 다른 곳으로는 보내지 않습니다.
  - 그 밖에는 토지이음 자기 사이트 안에서만 동작합니다. 단, 이 창을 양주 대시보드가 열었을 때(window.opener)에만
    화면에 이미 나와 있는 고시이력(고시번호·기관·날짜·제목)을 대시보드 창에 넘겨 줍니다 (공개 정보, 다른 곳으로는 보내지 않음).
  - PDF 고르는 순서: 이름에 「고시문」이 있는 PDF → 고시번호가 들어간 PDF → 첫 번째 PDF.
    PDF가 없으면(HWP만 있는 경우 등) 고시 상세 화면을 새 탭에 엽니다.
*/
(function () {
  'use strict';
  // 양주 대시보드: 설치됨 표시만 남기고 끝
  if (location.hostname.endsWith('github.io')) {
    document.documentElement.setAttribute('data-yangju-userscript', '1.4.0');
    document.documentElement.setAttribute('data-yangju-bg', '1');   // 창 없이 고시이력 받기 가능
    const gx = (url, headers) => new Promise((ok, no) => GM_xmlhttpRequest({ method: 'GET', url, headers: headers || {}, timeout: 40000,
      onload: r => r.status === 200 ? ok(r.responseText) : no(new Error('토지이음 응답 ' + r.status)),
      onerror: () => no(new Error('토지이음에 연결하지 못함')), ontimeout: () => no(new Error('토지이음 응답 시간 초과')) }));
    const pick = (html, re) => { let v = null; html.split('\n').forEach(l => { if (/^\s*\/\//.test(l)) return; const m = l.match(re); if (m) v = m; }); return v; };
    window.addEventListener('message', async e => {
      const d = e.data;
      if (e.source !== window || !d || d.type !== 'yangju-eum-fetch' || !/^\d{19}$/.test(String(d.pnu || ''))) return;
      const pnu = d.pnu, ref = 'https://www.eum.go.kr/web/cp/cv/cvUpisDet.jsp?pnu=' + pnu;
      try {
        // 토지이음 「도시계획 열람」 화면이 하는 순서 그대로: 화면 → 지구 정보(pnu_analysis) → 고시이력(selectListNtfcHistByRec)
        const html = await gx(ref);
        const sm = pick(html, /setMap\('\d+'\s*,\s*'(\d+)'\s*,\s*'([^']+)'/);
        if (!sm) throw new Error('토지이음 화면 형식이 바뀜');
        const conn = (pick(html, /getUpisUrlConnector\s*=\s*"([^"]+)"/) || [0, '/web/api/Upis/UrlConnector.jsp'])[1];
        const sel = (pick(html, /selectNtfcByPnu\s*=\s*"([^"]+)"/) || [0, '/upispweb/linkmgmt/api/selectListNtfcHistByRec'])[1];
        const jg = JSON.parse(await gx(`${sm[2]}/MapPlan?req=pnu_analysis&version=${sm[1]}&pnus=${pnu}`));
        const list = (jg.jigu_info || []).filter(it => it.wtnnc_sn).map(it => ({
          type: /CB/.test(it.fd_code || '') ? 'UQ150' : /DA/.test(it.fd_code || '') ? 'UQ160' : (it.type || 'UQ110'), wtnnc_cd: it.wtnnc_sn, siteCd: it.wtnnc_sn.substr(0, 5) }));
        let data = {};
        if (list.length) {
          const txt = (await gx(`https://www.eum.go.kr${conn}?url=${sel}&json=${encodeURIComponent(JSON.stringify(list))}`, { Referer: ref })).trim();
          if (!txt) throw new Error('토지이음이 빈 답을 보냄');
          data = JSON.parse(txt);
        }
        const items = Object.keys(data).filter(k => /_ntfcList$/.test(k) && Array.isArray(data[k]) && data[k].length)
          .map(k => ({ wtnnc: k.replace(/_ntfcList$/, ''), ucode_nm: data[k][0].ucode_nm || '',
            list: data[k].filter(n => n && n.notice_no).map(n => ({ org_cd: n.org_cd, organ_nm: n.organ_nm, notice_no: n.notice_no, notice_date: n.notice_date, title: n.title })) }));
        window.postMessage({ type: 'yangju-eum-ntfc', pnu, items, bg: true }, location.origin);
      } catch (err) {
        window.postMessage({ type: 'yangju-eum-ntfc-err', pnu, msg: String(err && err.message || err) }, location.origin);
      }
    });
    return;
  }
  const W = (typeof unsafeWindow !== 'undefined') ? unsafeWindow : window;
  const BASE = location.origin + '/web';
  const MARK = 'data-pdfbtn';

  // ---------- EUC-KR 인코딩 (토지이음은 파일 경로를 EUC-KR로 받음) ----------
  let eucMap = null;
  function eucEncode(s) {
    if (!eucMap) {
      eucMap = new Map();
      const td = new TextDecoder('euc-kr');
      for (let a = 0x81; a <= 0xFE; a++) for (let b = 0x41; b <= 0xFE; b++) {
        const ch = td.decode(new Uint8Array([a, b]));
        if (ch.length === 1 && ch !== '\uFFFD' && !eucMap.has(ch)) eucMap.set(ch, '%' + a.toString(16).toUpperCase() + '%' + b.toString(16).toUpperCase());
      }
    }
    return [...s].map(c => c.charCodeAt(0) < 128 ? encodeURIComponent(c) : (eucMap.get(c) || encodeURIComponent(c))).join('');
  }
  const decode = buf => new TextDecoder('euc-kr').decode(buf);

  // ---------- 고시 하나 → PDF ----------
  function detUrl(chrg, year, no) {
    return `${BASE}/gs/gv/gvGosiDet.jsp?seq=&gosi_no_chrg=${encodeURIComponent(chrg)}&gosi_no_year=${encodeURIComponent(year)}&gosi_no_no=${encodeURIComponent(no)}`;
  }

  function pickPdf(files, year, no) {
    const pdfs = files.filter(f => /\.pdf$/i.test(f));
    const num = new RegExp(year + '\\s*-\\s*' + no + '(?!\\d)');
    return pdfs.find(f => /고시문/.test(f.split('/').pop()))
        || pdfs.find(f => num.test(f.split('/').pop()))
        || pdfs[0] || null;
  }

  async function openPdf(chrg, year, no, label) {
    // 팝업 차단을 피하려고 클릭하자마자 새 탭부터 연다
    const w = window.open('', '_blank');
    if (w) {
      w.document.title = label + ' 불러오는 중';
      w.document.body.innerHTML = `<p style="font:15px sans-serif;padding:24px">📕 ${label} 고시문 PDF를 불러오는 중…</p>`;
    }
    const fallback = detUrl(chrg, year, no);
    try {
      const html = decode(await (await fetch(fallback, { credentials: 'same-origin' })).arrayBuffer());
      const seq = (html.match(/name="seq"[^>]*value="(\d+)"/) || [])[1];
      const files = [...html.matchAll(/download\('\/web\/FileDownload\.do',\s*'([^']+)'\)/g)].map(m => m[1]);
      const file = pickPdf(files, year, no);
      if (!seq || !file) throw new Error('PDF 첨부 없음');
      const res = await fetch(`${BASE}/FileDownload.do`, {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `file=${eucEncode(file)}&gosi=Y&seq=${seq}`
      });
      const buf = await res.arrayBuffer();
      if (!res.ok || String.fromCharCode(...new Uint8Array(buf.slice(0, 5))) !== '%PDF-') throw new Error('PDF가 아님');
      const url = URL.createObjectURL(new Blob([buf], { type: 'application/pdf' }));
      if (w) w.location.href = url; else window.open(url, '_blank');
      setTimeout(() => URL.revokeObjectURL(url), 10 * 60 * 1000);
    } catch (e) {
      console.warn('[고시 PDF]', label, e);
      if (w) w.location.href = fallback; else window.open(fallback, '_blank');
    }
  }

  // ---------- 버튼 ----------
  function makeBtn(chrg, year, no, label) {
    const b = document.createElement('a');
    b.href = 'javascript:void(0)';
    b.textContent = '📕PDF';
    b.title = label + ' 고시문 PDF 바로 열기';
    b.style.cssText = 'display:inline-block;margin:0 6px 0 3px;padding:0 5px;border:1px solid #c0392b;border-radius:3px;color:#c0392b;font-size:11px;line-height:17px;text-decoration:none;background:#fff;white-space:nowrap;vertical-align:middle';
    b.addEventListener('click', ev => { ev.preventDefault(); ev.stopPropagation(); openPdf(chrg, year, no, label); });
    return b;
  }

  // ① 「관련 고시 정보」 표의 고시제목과 ② 「고시별 조서정보」 팝업의 고시이력은 모두
  //    <a href="javascript:gosiLayer('지구코드', '순번')"> 링크이고, 그 고시 정보는 화면이 받아 둔 ntfcByPnuData에 있음
  function decorateGosiLinks() {
    document.querySelectorAll('a[href^="javascript:gosiLayer"]:not([' + MARK + '])').forEach(a => {
      const m = a.getAttribute('href').match(/gosiLayer\('([^']+)',\s*'(\d+)'\)/);
      const list = m && W.ntfcByPnuData && W.ntfcByPnuData[m[1] + '_ntfcList'];
      const it = list && list[+m[2]];
      if (!it || !it.org_cd || !it.notice_no) return;   // 자료가 아직 안 왔으면 다음에 다시
      a.setAttribute(MARK, '1');
      const [year, no] = String(it.notice_no).split('-');
      const btn = makeBtn(it.org_cd, year, no, `${it.organ_nm || ''} 고시 제${it.notice_no}호`);
      if (a.closest('#gosi_hist')) a.after(btn); else a.before(btn);
    });
  }

  // ③ 예비: 고시 상세로 가는 링크(gvGosiDet.jsp?gosi_no_chrg=..)가 있으면 거기에도
  function decorateDetLinks() {
    document.querySelectorAll('a[href*="gvGosiDet.jsp"][href*="gosi_no_chrg="]:not([' + MARK + '])').forEach(a => {
      a.setAttribute(MARK, '1');
      if (a.closest('.gosi_tree')) return;   // 팝업의 「고시내용 더보기」 버튼은 제외
      const u = new URL(a.getAttribute('href'), location.href);
      const chrg = u.searchParams.get('gosi_no_chrg'), year = u.searchParams.get('gosi_no_year'), no = u.searchParams.get('gosi_no_no');
      if (!chrg || !year || !no) return;
      a.before(makeBtn(chrg, year, no, `고시 제${year}-${no}호`));
    });
  }

  // 양주 대시보드와 연결: 대시보드가 「고시이력 주세요」(yangju-eum-req)라고 물으면 물어 온 창에 답함.
  // 대시보드가 연 창이면(opener) 먼저 보내기도 함. 보내는 것은 이 화면에 이미 나와 있는 고시이력뿐.
  const DASH = ['https://sunjinup5-dotcom.github.io', 'http://localhost:8080'];
  let sentSig = '', sentN = -1;
  function collect() {
    const data = W.ntfcByPnuData;
    const pnu = (document.getElementById('pnu') || {}).value || new URLSearchParams(location.search).get('pnu') || '';
    const items = data && typeof data === 'object' ? Object.keys(data).filter(k => /_ntfcList$/.test(k) && Array.isArray(data[k]) && data[k].length)
      .map(k => ({ wtnnc: k.replace(/_ntfcList$/, ''), ucode_nm: data[k][0].ucode_nm || '',
        list: data[k].filter(n => n && n.notice_no).map(n => ({ org_cd: n.org_cd, organ_nm: n.organ_nm, notice_no: n.notice_no, notice_date: n.notice_date, title: n.title })) })) : [];
    // 아직 불러오는 중이면 null. 「조회된 데이터가 없습니다」가 보이면 고시이력이 없는 필지
    const none = /조회된 데이터가 없습니다/.test((document.body && document.body.innerText) || '');
    if (!items.length && !none) return null;
    return { type: 'yangju-eum-ntfc', pnu, items };
  }
  function badge(text, ok) {
    let b = document.getElementById('yj-dash-badge');
    if (!b) { b = document.createElement('div'); b.id = 'yj-dash-badge';
      b.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:2147483647;font:12px Malgun Gothic,sans-serif;padding:6px 10px;border-radius:6px;box-shadow:0 2px 6px rgba(0,0,0,.25)';
      document.body.appendChild(b); }
    b.style.background = ok ? '#2f7d4f' : '#666'; b.style.color = '#fff'; b.textContent = text;
  }
  function reply(target, origin) {
    const m = collect(); if (!m) return false;
    try { target.postMessage(m, origin); } catch (e) { return false; }
    const n = m.items.reduce((s, it) => s + it.list.length, 0);
    if (n !== sentN) { sentN = n; badge(`양주 대시보드로 고시이력 ${n}건 보냄`, true); }
    return true;
  }
  window.addEventListener('message', e => {
    if (!DASH.includes(e.origin) || !e.data || e.data.type !== 'yangju-eum-req' || !e.source) return;
    if (!reply(e.source, e.origin)) badge('양주 대시보드: 고시이력 불러오는 중…', false);
  });
  function sendHistory() {
    const op = W.opener || window.opener; if (!op || op.closed) return;
    const m = collect(); if (!m) return;
    const sig = m.pnu + ':' + JSON.stringify(m.items).length;
    if (sig === sentSig) return;
    sentSig = sig;
    DASH.forEach(o => reply(op, o));
  }

  function run() { decorateGosiLinks(); decorateDetLinks(); sendHistory(); }
  setInterval(sendHistory, 1500);
  new MutationObserver(run).observe(document.body, { childList: true, subtree: true });
  run();
})();
