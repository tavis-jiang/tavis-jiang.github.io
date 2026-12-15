try {
  const theme=localStorage.getItem('la-theme');
  if(theme==='dark') document.documentElement.dataset.theme='dark';
  const size=Number(localStorage.getItem('la-font'));
  if([16,18,20,22].includes(size)) document.documentElement.style.setProperty('--reading-size',size+'px');
} catch {}
