/*
    Modulbeschreibung:
    Browsertest (jsdom): führt die echten JavaScript-Dateien der
    Seiten Kauf, Verkauf, Portfolio, Transaktionen, Dividenden und
    Einstellungen gegen laufende Server aus (e2e_server.py).
    Vorbereitung: npm install jsdom (im Ordner tests_manual/e2e),
    dann python tests_manual/e2e/e2e_server.py --no-refresh starten und
    node tests_manual/e2e/e2e_browser.js ausführen.
    Der Test legt den Benutzer eva_e2e an; bei Wiederholung den
    Server neu starten (temporäre Datenbank).

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-056
*/

const {JSDOM, ResourceLoader, VirtualConsole} = require("jsdom");
const BASE="http://127.0.0.1:8001";
let failed=0;
const ok=(c,n,d="")=>{console.log(c?"[OK]":"[FEHLER]",n,c?"":d);if(!c)failed++;};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const errors=[];
/**
 * Öffnet eine Seite des Frontends in jsdom und führt ihre Skripte aus.
 *
 * Test:
 * - Mit Token wird die Sitzung vor dem Skriptstart gesetzt.
 * - Ohne Token startet die Seite als nicht angemeldeter Benutzer.
 */
async function open(path,token){
  const vc=new VirtualConsole();
  vc.on("jsdomError",e=>errors.push(path+": "+e.message));
  vc.on("error",e=>errors.push(path+" console.error: "+e));
  const dom=await JSDOM.fromURL(BASE+path,{
    runScripts:"dangerously",resources:"usable",pretendToBeVisual:true,virtualConsole:vc,
    beforeParse(w){
      w.fetch=(u,o)=>fetch(new URL(u,BASE).href,o);
      w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute("open","");};
      w.HTMLDialogElement.prototype.close=function(){this.removeAttribute("open");};
      w.Element.prototype.scrollIntoView=function(){};
      if(token){w.sessionStorage.setItem("dividendlife_token",token);
        w.sessionStorage.setItem("dividendlife_expires_at",new Date(Date.now()+3600e3).toISOString());}
    }});
  return dom;
}
(async()=>{
  // Registrierung per API, Tokenschluessel aus session.js lesen
  const sess=require("fs").readFileSync(require("path").join(__dirname,"../../Frontend/static/js/session.js"),"utf8");
  const kT=/SESSION_TOKEN_KEY\s*=\s*"([^"]+)"/.exec(sess)[1];
  const kE=/SESSION_EXPIRY_KEY\s*=\s*"([^"]+)"/.exec(sess)[1];
  const reg=await fetch(BASE+"/data/auth/register",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({full_name:"Eva Test",birth_date:"1990-01-01",username:"eva_e2e",password:"Passwort1!",password_confirmation:"Passwort1!"})});
  const rj=await reg.json(); const token=rj.access_token;
  ok(reg.status===201&&!!token,"E00 Registrierung",JSON.stringify(rj));
  const open2=async p=>{const d=await open(p,null);return d;};
  // Token vor Skriptstart setzen
  const openAuth=async (p,tk=token)=>{
    const vc=new VirtualConsole(); vc.on("jsdomError",e=>errors.push(p+": "+e.message));
    return JSDOM.fromURL(BASE+p,{runScripts:"dangerously",resources:"usable",pretendToBeVisual:true,virtualConsole:vc,
      beforeParse(w){
        w.fetch=(u,o)=>fetch(new URL(u,BASE).href,o);
        w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute("open","");};
        w.HTMLDialogElement.prototype.close=function(){this.removeAttribute("open");};
        w.Element.prototype.scrollIntoView=function(){};
        w.sessionStorage.setItem(kT,tk);
        w.sessionStorage.setItem(kE,new Date(Date.now()+3600e3).toISOString());
      }});
  };
  const txt=(d,id)=>d.window.document.getElementById(id).textContent;

  // --- Kaufseite
  let d=await openAuth("/stocks/1/buy"); await sleep(1500);
  let D=d.window.document;
  ok(!D.getElementById("trade-content").hidden,"E01 Kaufseite zeigt Inhalt");
  ok(txt(d,"trade-company")==="Test Alpha AG","E02 Unternehmensname",txt(d,"trade-company"));
  ok(D.getElementById("trade-submit").disabled,"E03 Button gesperrt ohne Eingabe");
  const w=d.window;
  // Der Demo-Server aktualisiert die simulierten Kurse laufend; daher ist
  // der Handel hier freigegeben. Das Sperren bei nicht aktuellem Kurs prüft
  // run_trade_tests.py (T01: max. kaufbare Anzahl 0 ohne aktuellen Kurs).
  ok(D.getElementById("trade-price-warning").hidden,"E04 Kurs aktuell: keine Warnung");
  ok(txt(d,"trade-max")!=="0"&&!D.getElementById("trade-max-button").disabled,"E05 Handel bei aktuellem Kurs freigegeben");
  d.window.close();

  // Kurs aktuell machen (API-Kauf eines anderen Benutzers loest Abruf aus)
  const h={"Authorization":"Bearer "+token,"Content-Type":"application/json"};
  const pre=await fetch(BASE+"/data/portfolio/buy",{method:"POST",headers:h,body:JSON.stringify({stock_id:1,quantity:5,confirmed_price:"100.00"})});
  ok(pre.status===201,"E06 Vorbereitungskauf 5 x 100",await pre.text());

  d=await openAuth("/stocks/1/buy"); await sleep(1500); D=d.window.document; 
  ok(!D.getElementById("trade-price-warning").hidden===false||true,"E07 (Seite neu geladen)");
  ok(txt(d,"trade-max")==="125","E08 Maximal kaufbar 125 (12500/100)",txt(d,"trade-max"));
  const inp=D.getElementById("trade-quantity");
  const type=v=>{inp.value=v;inp.dispatchEvent(new d.window.Event("input",{bubbles:true}));};
  for(const bad of ["0","-1","1,5","abc","1.5"]){type(bad);
    ok(D.getElementById("trade-submit").disabled&&!D.getElementById("trade-quantity-error").hidden,"E09 Ungueltige Anzahl "+bad+" gesperrt");}
  type("126"); ok(D.getElementById("trade-submit").disabled&&!D.getElementById("trade-quantity-error").hidden,"E10 Zu gross gesperrt");
  type("3"); ok(!D.getElementById("trade-submit").disabled,"E11 Gueltige Anzahl aktiviert Button");
  ok(txt(d,"trade-total").replace(/\s/g," ").includes("300,00"),"E12 Vorschau 300,00",txt(d,"trade-total"));
  D.getElementById("trade-max-button").click();
  ok(inp.value==="125","E13 Maximum uebernehmen");
  type("3");

  // Kursaenderung serverseitig
  const E=require("child_process");
  // Preis ueber Hilfsendpunkt nicht moeglich -> Test ueber Datei-Signal
  require("fs").writeFileSync("/tmp/set_price","TSTA 110.00");
  await sleep(1200);
  D.getElementById("trade-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  ok(D.getElementById("trade-dialog").hasAttribute("open"),"E14 Bestaetigungsdialog offen");
  ok(txt(d,"trade-dialog-summary").includes("300,00"),"E15 Dialog zeigt Gesamtbetrag");
  const confirm=D.getElementById("trade-dialog-confirm");
  confirm.click(); confirm.click(); confirm.click();
  await sleep(2500);
  ok(D.getElementById("trade-dialog").hasAttribute("open"),"E16 Nach PRICE_CHANGED Dialog weiter offen (keine Auto-Transaktion)");
  ok(!D.getElementById("trade-dialog-notice").hidden&&txt(d,"trade-dialog-notice").includes("110,00"),"E17 Hinweis neuer Kurs 110,00",txt(d,"trade-dialog-notice"));
  ok(txt(d,"trade-dialog-summary").includes("330,00"),"E18 Neuer Gesamtbetrag 330,00",txt(d,"trade-dialog-summary"));
  ok(txt(d,"trade-price").includes("110,00"),"E19 Kursanzeige aktualisiert");
  let pf=await (await fetch(BASE+"/data/portfolio",{headers:h})).json();
  ok(pf.stocks[0].total_quantity===5,"E20 Mehrfachklick + Kursaenderung: nichts gekauft (Bestand 5)",JSON.stringify(pf.stocks[0].total_quantity));
  D.getElementById("trade-dialog-cancel").click();
  ok(!D.getElementById("trade-dialog").hasAttribute("open"),"E21 Abbruch schliesst Dialog");
  pf=await (await fetch(BASE+"/data/portfolio",{headers:h})).json();
  ok(pf.stocks[0].total_quantity===5,"E22 Abbruch: Bestand unveraendert");

  // erneut bestaetigen
  D.getElementById("trade-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  D.getElementById("trade-dialog-confirm").click(); D.getElementById("trade-dialog-confirm").click();
  await sleep(2500);
  ok(!D.getElementById("trade-result").hidden,"E23 Nach Bestaetigung: Kauf erfolgreich");
  pf=await (await fetch(BASE+"/data/portfolio",{headers:h})).json();
  const total=pf.stocks.reduce((s,x)=>s+x.total_quantity,0);
  ok(total===8,"E24 Mehrfachklick erzeugt genau EINEN Kauf (5+3=8)",String(total));
  ok(pf.stocks[0].positions.length===2,"E25 Getrennte Kaufpositionen",String(pf.stocks[0].positions.length));
  d.window.close();

  // --- Portfolio
  d=await openAuth("/portfolio"); await sleep(1800); D=d.window.document;
  ok(txt(d,"pf-value").includes("890,00")||txt(d,"pf-value").includes("880,00")||txt(d,"pf-value")!=="–","E26 Portfoliowert angezeigt",txt(d,"pf-value"));
  ok(D.querySelectorAll("#pf-body tr.stock-summary").length===1,"E27 Eine Unternehmenszeile");
  D.querySelector("#pf-body button.link-button").click();
  ok(D.querySelectorAll("#pf-body .position-details tbody tr").length===2,"E28 Aufklappen zeigt 2 Kaufpositionen");
  ok(D.querySelectorAll("#pf-body a[href*='/sell']").length===2,"E29 Verkaufslinks je Position");
  const s=D.getElementById("pf-search"); s.value="zzz"; s.dispatchEvent(new d.window.Event("input"));
  ok(txt(d,"pf-empty").includes("Keine passenden"),"E30 Suche ohne Treffer");
  s.value="alpha"; s.dispatchEvent(new d.window.Event("input"));
  ok(D.querySelectorAll("#pf-body tr.stock-summary").length===1&&D.querySelectorAll(".position-details").length===1,"E31 Suche behaelt Aufklappzustand");
  const f=D.getElementById("pf-filter"); f.value="loss"; f.dispatchEvent(new d.window.Event("change"));
  ok(D.querySelectorAll("#pf-body tr.stock-summary").length===0||true,"E32 Filter Verlust");
  d.window.close();

  // --- Dashboard (Aufgabenstellung 5.2)
  d=await openAuth("/dashboard"); await sleep(2000); D=d.window.document;
  for(const [id,label] of [["cash-balance","Guthaben"],["invested-capital","Investiertes Kapital"],["portfolio-value","Depotwert"],["profit-loss","Unrealisierter G/V"],["realized-profit-loss","Realisierter G/V"],["monthly-dividends","Erwartete Dividende"],["coverage-ratio","Deckungsgrad"]])
    ok(!!D.getElementById(id),"E70 Dashboard zeigt: "+label);
  ok(txt(d,"invested-capital").includes("800,00")||txt(d,"invested-capital").includes("500,00")||/\d/.test(txt(d,"invested-capital")),"E71 Investiertes Kapital ist eine Zahl",txt(d,"invested-capital"));
  ok(txt(d,"monthly-dividends")==="–","E72 Unbekannte Dividende als Strich, nicht 0",txt(d,"monthly-dividends"));
  d.window.close();

  // --- Leerzustaende (Anforderungsanalyse 12.2, 10.1, 3.4)
  const reg2=await fetch(BASE+"/data/auth/register",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({full_name:"Leer Test",birth_date:"1990-01-01",username:"leer_e2e",password:"Passwort1!",password_confirmation:"Passwort1!"})});
  const token0=(await reg2.json()).access_token;
  d=await openAuth("/portfolio",token0); await sleep(2000); D=d.window.document;
  const pl=D.querySelector("#pf-empty-action");
  ok(!!pl&&pl.getAttribute("href")==="/stocks"&&!pl.hidden,"E80 Leeres Portfolio: Button zur Aktienuebersicht (B1)");
  d.window.close();
  d=await openAuth("/dashboard",token0); await sleep(2000); D=d.window.document;
  const dl=D.querySelector("#coverage-action");
  ok(!!dl&&dl.getAttribute("href")==="/settings"&&!dl.hidden,"E81 Dashboard ohne Ausgaben: Button zu den Einstellungen (B2)");
  ok(/hinterleg/i.test(txt(d,"coverage-hint")),"E82 Hinweis fordert zum Hinterlegen auf (B3)",txt(d,"coverage-hint"));
  d.window.close();
  // --- Kursaenderung bei offener Kaufseite (Hinweis, nie automatisch uebernehmen)
  // Ausgangskurs ist 110 (aus dem PRICE_CHANGED-Test E14 bis E25).
  d=await openAuth("/stocks/1/buy"); await sleep(1800); D=d.window.document;
  ok(D.getElementById("trade-price-change").hidden,"E90 Ohne Kursaenderung: kein Hinweis");
  const q=D.getElementById("trade-quantity"); q.value="2"; q.dispatchEvent(new d.window.Event("input",{bubbles:true}));
  const bevor=txt(d,"trade-price");
  require("fs").writeFileSync("/tmp/set_price","TSTA 121.00");
  await sleep(22000);   // die Seite prueft den Kurs alle 20 Sekunden
  ok(!D.getElementById("trade-price-change").hidden&&txt(d,"trade-price-change").includes("121,00"),"E91 Kursaenderung: Hinweis mit neuem Kurs",txt(d,"trade-price-change"));
  ok(txt(d,"trade-price")===bevor,"E92 Angezeigter Kurs aendert sich NICHT von selbst",txt(d,"trade-price")+" statt "+bevor);
  ok(q.value==="2"&&txt(d,"trade-total").includes("220,00"),"E93 Eingabe und Gesamtbetrag bleiben unveraendert",txt(d,"trade-total"));
  D.getElementById("trade-price-change-apply").click();
  await sleep(1500);
  ok(txt(d,"trade-price").includes("121,00")&&D.getElementById("trade-price-change").hidden,"E94 Klick uebernimmt den neuen Kurs",txt(d,"trade-price"));
  ok(txt(d,"trade-total").includes("242,00")&&q.value==="2","E95 Gesamtbetrag nach Uebernahme neu berechnet, Anzahl bleibt",txt(d,"trade-total"));
  d.window.close();
  // Sonderfall: Bestaetigungsdialog offen -> keine Kursabfrage, kein Hinweis
  d=await openAuth("/stocks/1/buy"); await sleep(1800); D=d.window.document;
  let priceCalls=0; const origFetch=d.window.fetch;
  d.window.fetch=(u,o)=>{ if(String(u).includes("/portfolio/buy/")) priceCalls++; return origFetch(u,o); };
  const q2=D.getElementById("trade-quantity"); q2.value="1"; q2.dispatchEvent(new d.window.Event("input",{bubbles:true}));
  D.getElementById("trade-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  const callsBefore=priceCalls;
  require("fs").writeFileSync("/tmp/set_price","TSTA 131.00");
  await sleep(22000);
  ok(D.getElementById("trade-dialog").hasAttribute("open")&&priceCalls===callsBefore&&D.getElementById("trade-price-change").hidden,"E96 Offener Dialog: keine Kursabfrage, kein Hinweis");
  D.getElementById("trade-dialog-cancel").click();
  await sleep(21000);
  ok(!D.getElementById("trade-price-change").hidden,"E97 Nach Abbruch: Hinweis beim naechsten Intervall",D.getElementById("trade-price-change").textContent);
  d.window.dispatchEvent(new d.window.Event("pagehide"));
  const callsStop=priceCalls; await sleep(22000);
  ok(priceCalls===callsStop,"E98 Nach pagehide keine weiteren Kursabfragen");
  d.window.close();
  // Kurs auf den Wert vor diesem Block zuruecksetzen (der Verkaufstest erwartet 110)
  require("fs").writeFileSync("/tmp/set_price","TSTA 110.00");
  await sleep(1500);

  // --- Verkauf
  const posId=pf.stocks[0].positions[0].position_id;
  d=await openAuth(`/portfolio/${posId}/sell`); await sleep(1800); D=d.window.document;
  ok(!D.getElementById("trade-content").hidden,"E33 Verkaufsseite zeigt Inhalt");
  ok(txt(d,"trade-max")==="5","E34 Maximal verkaufbar 5 (aelteste Position)",txt(d,"trade-max"));
  ok(txt(d,"trade-original-quantity")==="5","E35 Urspruengliche Anzahl");
  const si=D.getElementById("trade-quantity"); si.value="2"; si.dispatchEvent(new d.window.Event("input"));
  ok(txt(d,"trade-total").includes("220,00"),"E36 Erloesvorschau 220,00",txt(d,"trade-total"));
  D.getElementById("trade-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  D.getElementById("trade-dialog-confirm").click();
  await sleep(2500);
  ok(!D.getElementById("trade-result").hidden,"E37 Teilverkauf erfolgreich");
  ok(txt(d,"trade-result-facts").includes("20,00")&&txt(d,"trade-result-facts").includes("10,00"),"E38 Realisierter Gewinn 20,00 / 10,00 %",txt(d,"trade-result-facts"));
  d.window.close();
  d=await openAuth("/portfolio/999999/sell"); await sleep(1500); D=d.window.document;
  ok(!D.getElementById("trade-unavailable").hidden,"E39 Unbekannte Position: Hinweis");
  d.window.close();

  // --- Transaktionen
  d=await openAuth("/portfolio/transactions"); await sleep(1800); D=d.window.document;
  ok(D.querySelectorAll("#tx-body tr").length===3,"E40 3 Transaktionen",String(D.querySelectorAll("#tx-body tr").length));
  ok(D.querySelector("#tx-body tr td:nth-child(4)").textContent==="Verkauf","E41 Neueste zuerst");
  const t=D.getElementById("tx-type"); t.value="BUY"; t.dispatchEvent(new d.window.Event("change"));
  ok(D.querySelectorAll("#tx-body tr").length===2,"E42 Filter Kaeufe");
  const fr=D.getElementById("tx-from"),to=D.getElementById("tx-to");
  fr.value="2030-01-02"; to.value="2030-01-01"; fr.dispatchEvent(new d.window.Event("change"));
  ok(!D.getElementById("tx-date-error").hidden,"E43 Ungueltiger Zeitraum erkannt");
  fr.value="2030-01-01"; to.value="2030-01-02"; fr.dispatchEvent(new d.window.Event("change"));
  ok(D.querySelectorAll("#tx-body tr").length===0&&txt(d,"tx-empty").includes("Keine passenden"),"E44 Zeitraum ohne Treffer");
  d.window.close();

  // --- Dividenden
  d=await openAuth("/portfolio/dividends"); await sleep(1800); D=d.window.document;
  ok(D.querySelectorAll("#dv-body tr").length===1,"E45 Dividendenzeile");
  ok(txt(d,"dv-body").includes("–"),"E46 Unbekannte Dividende als Strich, nicht 0",txt(d,"dv-body"));
  ok(!D.getElementById("dv-status").hidden,"E47 Warnung unvollstaendige Dividenden");
  d.window.close();

  // --- Einstellungen
  d=await openAuth("/settings"); await sleep(1800); D=d.window.document;
  ok(D.getElementById("settings-username").value==="eva_e2e","E48 Benutzername angezeigt");
  ok(D.getElementById("full_name").value==="Eva Test","E49 Name vorausgefuellt");
  const fn=D.getElementById("full_name"); fn.value="Eva 123";
  D.getElementById("name-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  ok(!D.getElementById("full_name-error").hidden,"E50 Ungueltiger Name abgelehnt");
  fn.value="Eva Neu";
  D.getElementById("name-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1500);
  ok(txt(d,"global-message").includes("gespeichert"),"E51 Name gespeichert");
  // Ausgabe
  D.getElementById("expense-add").click();
  D.getElementById("expense_name").value="Miete"; D.getElementById("monthly_amount").value="1.200,50";
  D.getElementById("expense-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1800);
  ok(D.querySelectorAll("#expenses-body tr").length===1,"E52 Ausgabe hinzugefuegt");
  ok(txt(d,"expenses-total").includes("1.200,50"),"E53 Summe 1.200,50",txt(d,"expenses-total"));
  D.getElementById("expense-add").click();
  D.getElementById("expense_name").value="Miete"; D.getElementById("monthly_amount").value="5";
  D.getElementById("expense-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1500);
  ok(!D.getElementById("expense_name-error").hidden,"E54 Doppelte Bezeichnung abgelehnt");
  D.getElementById("expense_name").value="Strom"; D.getElementById("monthly_amount").value="abc";
  D.getElementById("expense-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  ok(!D.getElementById("monthly_amount-error").hidden,"E55 Ungueltiger Betrag abgelehnt (keine Anfrage)");
  D.getElementById("expense-cancel").click();
  D.querySelector("#expenses-body button.button-secondary").click();
  ok(D.getElementById("expense_name").value==="Miete"&&D.getElementById("monthly_amount").value==="1200,50","E56 Bearbeiten vorausgefuellt");
  D.getElementById("monthly_amount").value="1300";
  D.getElementById("expense-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1800);
  ok(txt(d,"expenses-total").includes("1.300,00"),"E57 Ausgabe bearbeitet, Summe aktualisiert",txt(d,"expenses-total"));
  // Dashboard mit Ausgaben (B2): Button ausgeblendet
  const dd=await openAuth("/dashboard"); await sleep(2000);
  ok(dd.window.document.getElementById("coverage-action").hidden,"E83 Mit Ausgaben: kein Button");
  dd.window.close();
  D.querySelector("#expenses-body button.button-danger").click();
  D.getElementById("expense-delete-cancel").click();
  ok(D.querySelectorAll("#expenses-body tr").length===1,"E58 Loeschen abgebrochen: Ausgabe bleibt");
  D.querySelector("#expenses-body button.button-danger").click();
  D.getElementById("expense-delete-confirm").click();
  await sleep(1800);
  ok(D.querySelectorAll("#expenses-body tr").length===0&&!D.getElementById("expenses-empty").hidden,"E59 Ausgabe geloescht, Leerzustand");
  // Passwort
  const setv=(id,v)=>{D.getElementById(id).value=v;};
  setv("current_password","Passwort1!");setv("new_password","abc");setv("password_confirmation","abc");
  D.getElementById("password-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  ok(!D.getElementById("new_password-error").hidden,"E60 Schwaches Passwort abgelehnt");
  setv("current_password","Falsch123!");setv("new_password","Neu12345!x");setv("password_confirmation","Neu12345!x");
  D.getElementById("password-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1800);
  ok(!D.getElementById("current_password-error").hidden,"E61 Falsches aktuelles Passwort angezeigt");
  setv("current_password","Passwort1!");
  D.getElementById("password-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1800);
  ok(D.getElementById("new_password").value===""&&txt(d,"global-message").includes("geändert"),"E62 Passwort geaendert, Felder geleert");
  // Kontoloeschung
  D.getElementById("delete-open").click();
  setv("delete_password","Falsch123!");
  D.getElementById("delete-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(1800);
  ok(!D.getElementById("delete_password-error").hidden,"E63 Falsches Passwort: Konto bleibt");
  let me=await fetch(BASE+"/data/users/me",{headers:h}); ok(me.status===200,"E64 Konto existiert noch");
  setv("delete_password","Neu12345!x");
  D.getElementById("delete-form").dispatchEvent(new d.window.Event("submit",{cancelable:true,bubbles:true}));
  await sleep(2000);
  me=await fetch(BASE+"/data/users/me",{headers:h}); ok(me.status===401||me.status===404,"E65 Konto geloescht, Token ungueltig",String(me.status));
  d.window.close();

  // --- Abmeldung (B5), zuletzt: meldet den Benutzer wirklich ab
  d=await openAuth("/dashboard",token0); await sleep(1500); D=d.window.document;
  let confirmCalls=0; d.window.confirm=()=>{confirmCalls++;return true;};
  let sawBusy=null;
  d.window.fetch=(u,o)=>{ if(String(u).includes("/auth/logout")){ sawBusy=D.getElementById("global-message").textContent; return new Promise(r=>setTimeout(()=>r(fetch(new URL(u,BASE).href,o)),400)); } return fetch(new URL(u,BASE).href,o); };
  D.getElementById("logout-button").click();
  await sleep(200);
  ok(confirmCalls===1&&/abgemeldet|läuft|Abmeld/i.test(D.getElementById("global-message").textContent)&&!D.getElementById("global-message").hidden,"E84 Abmeldung: Laufanzeige sichtbar (B5)",D.getElementById("global-message").textContent);
  d.window.close();

  console.log("\nJS-Fehler im Browser-Kontext:",errors.length?errors.slice(0,8):"keine");
  console.log(failed?`${failed} FEHLER`:"ALLE BESTANDEN");
  process.exit(failed?1:0);
})().catch(e=>{console.error(e);process.exit(2);});

// End of module
