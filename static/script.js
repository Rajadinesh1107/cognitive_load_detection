let scores=[]

const ctx=document.getElementById("chart")

const chart=new Chart(ctx,{
type:'line',
data:{
labels:[],
datasets:[{
label:"Cognitive Load",
data:scores,
borderColor:"#22d3ee",
borderWidth:3,
tension:0.4
}]
}
})

function analyze(){

fetch('/analyze')

.then(res=>res.json())

.then(data=>{

document.getElementById("score").innerText=data.score
document.getElementById("status").innerText=data.status
document.getElementById("emotion").innerText=data.emotion

scores.push(data.score)

chart.data.labels.push(scores.length)

chart.update()

if(data.score>50){

document.getElementById("alert").style.display="flex"

}

})

}

function closeAlert(){

document.getElementById("alert").style.display="none"

}
