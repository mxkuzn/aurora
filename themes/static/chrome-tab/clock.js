
function tick(){
 const d = new Date();
 document.querySelector("time").textContent=d.toLocaleTimeString("en-GB",{hour:"2-digit",minute:"2-digit"});
 document.getElementById("day").textContent=d.toLocaleDateString("en-GB",{weekday:"short",day:"2-digit",month:"short"}).toUpperCase();
}
tick(); setInterval(tick,10000);
