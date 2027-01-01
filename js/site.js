(function(){
  var btn=document.querySelector('.menu-btn'),nav=document.querySelector('.mainnav');
  if(btn&&nav)btn.addEventListener('click',function(){var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o)});
  document.querySelectorAll('.dd>button').forEach(function(b){b.addEventListener('click',function(){var li=b.parentNode,o=li.classList.toggle('open');b.setAttribute('aria-expanded',o)})});
  var f=document.getElementById('inquiry');
  if(f)f.addEventListener('submit',function(e){
    e.preventDefault();
    if(!f.name.value||!f.email.value){f.reportValidity();return}
    var d=new FormData(f),lines=[];d.forEach(function(v,k){if(v)lines.push(k.charAt(0).toUpperCase()+k.slice(1)+': '+v)});
    location.href='mailto:info@scyachtmanagement.com?subject='+encodeURIComponent('Walk-through request: '+(f.vessel.value||f.name.value))+'&body='+encodeURIComponent(lines.join('\n'));
  });
})();

(function(){
  // Reduced motion: no autoplaying video (also stops lazy videos from starting later)
  var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)');
  function sync(on){if(!on)return;document.querySelectorAll('video[autoplay]').forEach(function(v){v.removeAttribute('autoplay');v.pause()})}
  if(rm){sync(rm.matches);if(rm.addEventListener)rm.addEventListener('change',function(e){sync(e.matches)})}
  // Lazy video: native where supported; otherwise hold the download until the video nears the viewport
  var native=Object.prototype.hasOwnProperty.call(HTMLMediaElement.prototype,'loading');
  if(native||!('IntersectionObserver' in window))return;
  var io=new IntersectionObserver(function(es,o){es.forEach(function(e){
    if(!e.isIntersecting)return;var v=e.target;
    v.querySelectorAll('source[data-src]').forEach(function(x){x.src=x.dataset.src;delete x.dataset.src});
    v.load();
    if(v.dataset.autoplay&&!(rm&&rm.matches)){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){})}
    o.unobserve(v);
  })},{rootMargin:'200px 0px'});
  document.querySelectorAll('video[loading="lazy"]').forEach(function(v){
    if(v.hasAttribute('autoplay')){v.dataset.autoplay='1';v.removeAttribute('autoplay')}
    v.pause();v.preload='none';
    v.querySelectorAll('source[src]').forEach(function(x){x.dataset.src=x.getAttribute('src');x.removeAttribute('src')});
    v.load();io.observe(v);
  });
})();

(function(){
  // Accessibility: scrolling tables reachable by keyboard
  function tables(){document.querySelectorAll('.scroll').forEach(function(t){
    if(t.scrollWidth>t.clientWidth){t.tabIndex=0;t.setAttribute('role','region');t.setAttribute('aria-label','Table, scrolls sideways')}
    else{t.removeAttribute('tabindex');t.removeAttribute('role');t.removeAttribute('aria-label')}
  })}
  tables();addEventListener('resize',tables);addEventListener('load',tables);
  // Accessibility: one button pauses and resumes every moving video on the page
  var hero=document.querySelector('.hero');
  if(!hero||!hero.querySelector('video')||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))return;
  var off=false,held=[],b=document.createElement('button');
  b.type='button';b.className='vidctl';b.textContent='Pause videos';
  function hold(v){if(held.indexOf(v)<0)held.push(v);v.pause()}
  document.addEventListener('play',function(e){if(off)hold(e.target)},true);
  b.addEventListener('click',function(){
    off=!off;b.textContent=off?'Play videos':'Pause videos';
    if(off)document.querySelectorAll('video').forEach(function(v){if(!v.paused)hold(v)});
    else held.splice(0).forEach(function(v){var p=v.play();if(p&&p.catch)p.catch(function(){})});
  });
  hero.appendChild(b);
})();
