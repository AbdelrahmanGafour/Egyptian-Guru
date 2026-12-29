// يطبق الوضع المحفوظ قبل رسم الصفحة
(function () {
  var t, code;
  try { t = localStorage.getItem('theme'); code = localStorage.getItem('oop:lang'); } catch (e) {}
  if (/^(php|python|js|ts|java|cs|cpp)$/.test(code || '')) document.documentElement.dataset.code = code; // the language of the OOP course
  t = t || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  document.documentElement.dataset.theme = t;
})();
