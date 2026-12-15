"use strict";
// Offline, synthetic fixture only. No network I/O.
function experiment() {
  const be16 = n => [n >>> 8 & 255, n & 255];
  const le16 = n => [n & 255, n >>> 8 & 255];
  const le32 = n => [n & 255, n >>> 8 & 255, n >>> 16 & 255, n >>> 24 & 255];
  const read16 = (a,i) => a[i]*256+a[i+1];
  const read32 = (a,i) => (a[i]+a[i+1]*256+a[i+2]*65536+a[i+3]*16777216) >>> 0;
  const hex = a => a.map(x=>x.toString(16).padStart(2,"0")).join("");
  const client=[192,0,2,10], server=[192,0,2,53];
  function packet(i, response) {
    const question=[3,108,97,98,7,101,120,97,109,112,108,101,0,0,1,0,1];
    const dns=[...be16(100+i),...be16(response?0x8180:0x0100),0,1,0,response?1:0,0,0,0,0,...question];
    if(response) dns.push(0xc0,0x0c,0,1,0,1,0,0,0,60,0,4,198,51,100,8);
    const udp=[...be16(response?53:53000+i),...be16(response?53000+i:53),...be16(8+dns.length),0,0,...dns];
    const ip=[0x45,0,...be16(20+udp.length),...be16(i*2+Number(response)),0,0,64,17,0,0,...(response?server:client),...(response?client:server)];
    let sum=0;
    for(let j=0;j<20;j+=2) sum+=read16(ip,j);
    while(sum>65535) sum=(sum&65535)+(sum>>>16);
    [ip[10],ip[11]]=be16(~sum&65535);
    return [...ip,...udp];
  }
  const records=Array.from({length:20},(_,i)=>[
    {t:1000*i,p:packet(i,false),i,response:false},
    {t:1000*i+100,p:packet(i,true),i,response:true}
  ]).flat();
  function capture(rows,snaplen) {
    const bytes=[0xd4,0xc3,0xb2,0xa1,...le16(2),...le16(4),...le32(0),...le32(0),...le32(snaplen),...le32(101)];
    for(const r of rows) {
      const p=r.p.slice(0,snaplen);
      bytes.push(...le32(1700000000),...le32(r.t),...le32(p.length),...le32(r.p.length),...p);
    }
    return bytes;
  }
  function analyse(bytes) {
    if(bytes.length<24 || read32(bytes,0)!==0xa1b2c3d4 || read32(bytes,20)!==101) throw Error("Unsupported fixture");
    const snap=read32(bytes,16), seen=new Set(), header=new Map(), full=new Map();
    let rows=0, duplicates=0, truncated=0, unclassified=0, reversals=0, last=-1;
    for(let off=24;off<bytes.length;) {
      if(off+16>bytes.length) throw Error("Incomplete record header");
      const sec=read32(bytes,off), us=read32(bytes,off+4), cap=read32(bytes,off+8), orig=read32(bytes,off+12);
      off+=16;
      if(us>=1000000 || cap>orig || cap>snap || off+cap>bytes.length) throw Error("Invalid record");
      const p=bytes.slice(off,off+cap); off+=cap; rows++;
      const t=sec*1000000+us;
      if(t<last) reversals++;
      last=t;
      if(cap<orig) truncated++;
      const sig=[sec,us,cap,orig,hex(p)].join(":");
      if(seen.has(sig)){duplicates++;continue;}
      seen.add(sig);
      if(p.length<40 || p[0]!==0x45 || p[9]!==17){unclassified++;continue;}
      const sport=read16(p,20), dport=read16(p,22), response=Boolean(p[30]&128);
      if(response?sport!==53:dport!==53){unclassified++;continue;}
      const src=p.slice(12,16).join("."),dst=p.slice(16,20).join(".");
      const key=response?[dst,dport,src,sport,read16(p,28)].join(":"):[src,sport,dst,dport,read16(p,28)].join(":");
      function add(map){const pair=map.get(key)||[false,false];pair[Number(response)]=true;map.set(key,pair);}
      add(header);
      if(cap===orig) add(full);
    }
    function counts(map) {
      let matched=0, queryOnly=0, responseOnly=0;
      for(const [q,r] of map.values()) {if(q&&r)matched++;else if(q)queryOnly++;else responseOnly++;}
      return {matched,queryOnly,responseOnly};
    }
    return {rows,duplicates,truncated,unclassified,reversals,header:counts(header),full:counts(full)};
  }
  const cases=[
    ["baseline",records,65535,[40,0,0,0,0,20,0,20,0]],
    ["four_missing_responses",records.filter(r=>!r.response||r.i>=4),65535,[36,0,0,0,0,16,4,16,4]],
    ["four_duplicate_responses",records.flatMap(r=>r.response&&r.i<4?[r,r]:[r]),65535,[44,4,0,0,0,20,0,20,0]],
    ["snaplen_60",records,60,[40,0,20,0,0,20,0,0,20]],
    ["snaplen_30",records,30,[40,0,40,40,0,0,0,0,0]],
    ["reverse_record_order",[...records].reverse(),65535,[40,0,0,0,39,20,0,20,0]]
  ];
  const results={}, captures={};
  for(const [name,rows,snaplen,expected] of cases){
    const bytes=capture(rows,snaplen), m=analyse(bytes);
    const actual=[m.rows,m.duplicates,m.truncated,m.unclassified,m.reversals,m.header.matched,m.header.queryOnly,m.full.matched,m.full.queryOnly];
    if(JSON.stringify(actual)!==JSON.stringify(expected)||m.header.responseOnly!==0||m.full.responseOnly!==0) throw Error(name+" failed: "+JSON.stringify(m));
    results[name]={snaplen,groundTruthTransactions:20,...m};captures[name]=bytes;
  }
  let rejected=0;
  for(const bad of [[],captures.baseline.slice(0,-1),[...captures.baseline.slice(0,32),255,255,255,255,...captures.baseline.slice(36)]]){
    try{analyse(bad);}catch{rejected++;}
  }
  if(rejected!==3) throw Error("Malformed file validation failed");
  return {results,checks:{scenariosPassed:6,malformedFilesRejected:3},captures};
}
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const out = process.argv[2] || "generated";
const {results, checks, captures} = experiment();
fs.mkdirSync(out, {recursive:true});
const hashes = {};
for (const [name, bytes] of Object.entries(captures)) {
  const data = Buffer.from(bytes);
  fs.writeFileSync(path.join(out, name + ".pcap"), data);
  hashes[name] = crypto.createHash("sha256").update(data).digest("hex");
}
fs.writeFileSync(path.join(out,"results.json"),JSON.stringify({results,checks},null,2)+"\n");
fs.writeFileSync(path.join(out,"sha256.json"),JSON.stringify(hashes,null,2)+"\n");
console.log(JSON.stringify({results,checks},null,2));
