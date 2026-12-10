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
