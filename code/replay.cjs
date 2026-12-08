'use strict';
const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'..'),D=JSON.parse(fs.readFileSync(path.join(root,'data/intercomm.json'),'utf8')),M=require('../site/dist/model.js');
const scenarios=[['reference','',1],['retrait_chefchaouen','hospital-06',1],['vitesse_75','',.75],['vitesse_50','',.5]].map(([name,id,speed])=>{const r=M.route(D,id,speed,60);return{name,closed:id,speed,served:r.served,mean:r.mean,above:r.above,cross:r.cross,flows:r.flows}});
fs.writeFileSync(path.join(root,'data/scenarios.json'),JSON.stringify(scenarios,null,2));console.log(scenarios.map(({flows,...r})=>r));
