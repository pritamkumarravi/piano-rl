const config = require('./config.json');
module.exports = async (req,res) => {
 res.setHeader('Cache-Control','no-store');
 if(req.method!=='POST') return res.status(405).json({error:'Use POST'});
 if(!process.env.TINKER_API_KEY || !process.env.DEMO_ACCESS_TOKEN) return res.status(503).json({error:'Live sampling is not configured. Saved examples are ready to play.'});
 if(req.headers.authorization!==`Bearer ${process.env.DEMO_ACCESS_TOKEN}`) return res.status(401).json({error:'Enter the demo access token to sample the model.'});
 const prompt=req.body?.prompt;
 if(typeof prompt!=='string'||!prompt.trim()||prompt.length>1200) return res.status(400).json({error:'Enter a prompt of 1–1200 characters.'});
 try {
 const upstream=await fetch('https://tinker.thinkingmachines.dev/services/tinker-prod/oai/api/v1/chat/completions',{method:'POST',headers:{Authorization:`Bearer ${process.env.TINKER_API_KEY}`,'Content-Type':'application/json'},body:JSON.stringify({model:config.checkpoint,messages:[{role:'system',content:config.system},{role:'user',content:prompt}],max_tokens:256,temperature:0,reasoning_effort:'none'}),signal:AbortSignal.timeout(50000)});
 if(!upstream.ok) return res.status(502).json({error:`Sampling provider returned HTTP ${upstream.status}. Try again shortly.`});
 const result=await upstream.json(); const code=result.choices?.[0]?.message?.content;
 if(typeof code!=='string') throw Error('No output');
 return res.status(200).json({code,usage:result.usage});
 }catch(e){return res.status(502).json({error:'Sampling did not complete. Please try again.'});}
};
