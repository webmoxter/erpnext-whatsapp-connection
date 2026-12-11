const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../erpnext_whatsapp_connection/public/js/send_by_whatsapp.js'), 'utf8');
function setup() {
  const shortcuts = new Map(), calls = [], dialogs = [];
  const window = {erpnext_whatsapp_connection: {}, setTimeout, cur_dialog: null};
  const frappe = {ui: {keys: {add_shortcut(s) {shortcuts.set(s.page, s);}}, Dialog: function(options) {
    this.options=options; this.fields_dict={message_template:{df:{}}};
    this.set_secondary_action_label=()=>{};this.set_secondary_action=()=>{};
    this.show=()=>{window.cur_dialog=this; dialogs.push(this);};
  }}, router:{on(){}}, get_route:()=>[], call:async options=>{
    calls.push(options);return {message:{recipients:[{value:'SYNTHETIC'}],templates:[{name:'default',message:'Sample',is_default:1}],print_formats:['Standard'],source_modified:'sample'}};
  }};
  const context={window,frappe,document:{},URLSearchParams, __:x=>x, $:()=>({on(){}})};
  vm.runInNewContext(source,context);
  const frm={page:{},doc:{__islocal:false},doctype:'Sales Invoice',docname:'SAMPLE',is_new:()=>false,
    add_custom_button(label,action){this.button=action;return {attr(){}};}};
  window.cur_frm=frm;
  return {window,frappe,frm,shortcuts,calls,dialogs,api:window.erpnext_whatsapp_connection};
}
const flush=()=>new Promise(resolve=>setImmediate(resolve));
test('Alt+W prepares the current saved document, opens composer, never queues delivery',async()=>{
 const s=setup();s.api.attach_document_button(s.frm);const key=s.shortcuts.get(s.frm.page);
 assert.equal(key.shortcut,'alt+w');assert.equal(key.page,s.frm.page);assert.equal(key.ignore_inputs,true);assert.equal(key.condition(),true);
 key.action();await flush();assert.equal(s.calls.length,1);assert.equal(s.calls[0].method,'erpnext_whatsapp_connection.api.prepare_document');
 assert.equal(s.calls[0].args.name,'SAMPLE');assert.equal(s.dialogs.length,1);assert.equal(s.dialogs[0].options.primary_action_label,'Send');assert.equal(key.condition(),false);
});
test('draft/new, inactive forms and open dialogs cannot trigger shortcut',()=>{
 const s=setup();s.frm.is_new=()=>true;s.api.attach_document_button(s.frm);assert.equal(s.shortcuts.size,0);
 s.frm.is_new=()=>false;s.api.attach_document_button(s.frm);const key=s.shortcuts.get(s.frm.page);
 s.window.cur_frm={};assert.equal(key.condition(),false);s.window.cur_frm=s.frm;
 s.window.cur_dialog={};assert.equal(key.condition(),false);s.window.cur_dialog=null;
 s.frm.doc.__islocal=true;assert.equal(key.condition(),false);
});
test('refresh replaces native page shortcut and repeated presses prepare only once',async()=>{
 const s=setup();s.api.attach_document_button(s.frm);s.api.attach_document_button(s.frm);assert.equal(s.shortcuts.size,1);
 const key=s.shortcuts.get(s.frm.page);key.action();key.action();await flush();assert.equal(s.calls.length,1);
});
test('failed preparation releases guard and button uses same checked path',async()=>{
 const s=setup();s.frappe.call=async()=>{throw Error('permission denied');};s.api.attach_document_button(s.frm);
 await assert.rejects(s.frm.button(),/permission denied/);assert.equal(s.frm.__whatsapp_composer_opening,false);
 assert.equal(s.dialogs.length,0);assert.equal(s.shortcuts.get(s.frm.page).condition(),true);
});
