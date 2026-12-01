/* Start the public application directly. No Firebase, sign-in or cloud reads. */
if (document.readyState === 'loading') await new Promise(resolve => document.addEventListener('DOMContentLoaded', resolve, {once: true}));
const nodes = [...document.querySelectorAll('script[data-cloud-src], script[data-cloud-inline]')];
window.ScholarAppLoader?.install(nodes);
for (const node of nodes.filter(node => !node.dataset.lazy && !node.hasAttribute('data-cloud-seed'))) {
  const script = document.createElement('script');
  if (node.dataset.cloudSrc) {
    const response = await fetch(new URL(node.dataset.cloudSrc, location.href));
    if (!response.ok) throw Error('無法載入 ' + node.dataset.cloudSrc);
    script.textContent = await response.text() + '\n//# sourceURL=' + node.dataset.cloudSrc;
  } else script.textContent = node.textContent;
  document.body.append(script);
}
window.dispatchEvent(new Event('scholar-apps-ready'));
const notice=document.createElement('aside');
notice.id='public-session-notice';
notice.textContent='免登入公開版 · 輸入資料僅保留於本次頁面，重新整理後清空';
notice.style.cssText='position:fixed;bottom:4px;left:50%;transform:translateX(-50%);z-index:9999;font:11px system-ui;color:#ddd;background:#18181be8;border:1px solid #ffffff20;border-radius:14px;padding:4px 10px;max-width:90vw;text-align:center;pointer-events:none';
document.body.append(notice);
