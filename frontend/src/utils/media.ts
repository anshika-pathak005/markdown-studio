export async function saveMedia(documentPath:string, input:Blob|string):Promise<string> {
  const blob=typeof input==='string'?await (async()=>{const response=await fetch(input,{credentials:'omit',referrerPolicy:'no-referrer'});if(!response.ok)throw Error('Image unavailable');return response.blob()})():input;
  if(blob.size>30*1024*1024)throw Error('Image exceeds 30 MB');
  const data=await new Promise<string>((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result));reader.onerror=reject;reader.readAsDataURL(blob)});
  const result=await window.pywebview?.api?.save_media(documentPath,data);
  if(!result?.success)throw Error(result?.error||'Save failed');
  return `![Image](${result.path})`;
}
