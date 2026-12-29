import { plan } from "./plan.js";
import { validate } from "./validate.js";

const state = { lang: location.hash === "#en" ? "en" : "ar" };

const words = {
  ar: {
    title: "مدقق أرقام الموبايل",
    subtitle: "اكتب رقم مصري وشوف هو إيه، ولا إيه الغلط فيه بالظبط، ولا التصحيح لو كان فيه تصحيح واحد بس.",
    langButton: "EN",
    tryHeading: "جرّب رقم",
    planHeading: "الخطة اللي بيتحقق عليها",
    thKind: "النوع",
    thPrefix: "البادئة",
    thWho: "لمين",
    notesHeading: "ليه الفحص بيقول السبب",
    runHeading: "شغّله",
    runNote: "بايثون بس، من غير أي مكتبة برّه.",
    footer: "المشروع 22 من 100",
    placeholder: "01012345678",
    okMobile: (operator) => `رقم موبايل على ${operator}.`,
    okLandline: (area) => `رقم أرضي في ${area}.`,
    national: "محلي",
    international: "دولي",
    formatted: "للقارئ",
    badService: (name) => `ده رقم ${name}، مش رقم يقدر يستقبل رسالة.`,
    badEmpty: "الخانة فاضية.",
    badNotDigits: (detail) => `فيه حاجة مش رقم: ${detail}`,
    badNoZero: "رقم الموبايل يبدأ بصفر وله 11 رقم؛ ده شكله موبايل من غير الصفر.",
    badNoZeroAtAll: "أي رقم في مصر يبدأ بصفر: صفر ثم كود المنطقة، ولا صفر ثم بادئة الموبايل.",
    badMobileLength: (actual) => `رقم الموبايل 11 رقم: صفر، وبادئة الشبكة، وتمانية أرقام؛ ده فيه ${actual}.`,
    badLandlineLength: (code, area, expected, actual) =>
      `الكود ${code} بتاع ${area}، وبعده ${expected - 1 - code.length} أرقام، يعني ${expected} في الإجمالي؛ ده فيه ${actual}.`,
    badUnknown: (actual, prefix) => `${actual} رقم، ومفيش بادئة موبايل ولا كود منطقة معروف بيبدأ بـ ${prefix}.`,
    suggest: "تقصد",
    mobileRow: "موبايل",
    landlineRow: "أرضي",
    serviceRow: "أرقام خدمات",
    landlineSummary: (count) => `${count} كود منطقة · القاهرة 02 · الإسكندرية 03 · أسوان 097 · والباقي في ملف الخطة`,
    serviceSummary: (count) => `الشرطة 122، الإسعاف 123، المطافي 180، و${count - 3} غيرهم: أرقام حقيقية ومش أرقام ناس`,
    sourceLead: "المصدر، ومقروء في",
    notes: [
      ["الطول والبادئة مع بعض.", "عشرة أرقام صح لرقم أرضي في القاهرة (0223456789) وغلط للموبايل (0101234567 ناقص رقم)، فالفحص بيعد الأرقام قبل ما يحكم. والبادئات نفسها بتتغير: العاشر من رمضان كان 015 وبقى 055 سنة 2017، عشان كده الخطة متسجلة بمصدرها وتاريخها."],
      ["مفيش تخمين.", "لو الرقم ناقص رقم، مفيش طريقة تعرف الرقم الناقص فين، فالأداة بتقول الطول الغلط وما تقترحش تصحيح. لو الرقم موبايل من غير الصفر، التصحيح واحد بس فبتقوله."],
      ["أرقام الخدمات مش أرقام ناس.", "122 و123 و180 أرقام حقيقية، ومش أرقام تستقبل رسالة. الفحص بيسميها بدل ما يقول غير صالح."],
      ["الاختبارات اتكتبت الأول.", "كل سلوك في الأداة ليه اختبار اتكتب قبل الكود وشافه فشل. سجل الفشل الأول محفوظ في المستودع."],
    ],
  },
  en: {
    title: "Egyptian phone numbers",
    subtitle: "Type an Egyptian number and see what it is, exactly what is wrong with it, and the fix when there is only one fix.",
    langButton: "العربية",
    tryHeading: "Try a number",
    planHeading: "The plan it checks against",
    thKind: "Kind",
    thPrefix: "Prefix",
    thWho: "Who",
    notesHeading: "Why the check gives a reason",
    runHeading: "Run it",
    runNote: "Python only, no outside packages.",
    footer: "Project 22 of 100",
    placeholder: "01012345678",
    okMobile: (operator) => `A mobile number on ${operator}.`,
    okLandline: (area) => `A landline in ${area}.`,
    national: "National",
    international: "International",
    formatted: "To read it",
    badService: (name) => `That is the ${name} number, not a number that can receive a message.`,
    badEmpty: "The field is empty.",
    badNotDigits: (detail) => `Something in there is not a digit: ${detail}`,
    badNoZero: "A mobile starts with 0 and has 11 digits; this looks like one without the 0.",
    badNoZeroAtAll: "A number in Egypt starts with 0: 0 then the area code, or 0 then a mobile prefix.",
    badMobileLength: (actual) => `A mobile has 11 digits: 0, the operator prefix, then eight digits; this has ${actual}.`,
    badLandlineLength: (code, area, expected, actual) =>
      `0${code} is ${area}, with ${expected - 1 - code.length} digits after the area code, so ${expected} in all; this has ${actual}.`,
    badUnknown: (actual, prefix) => `${actual} digits, and no mobile prefix or known area code starts with ${prefix}.`,
    suggest: "Did you mean",
    mobileRow: "Mobile",
    landlineRow: "Landline",
    serviceRow: "Service numbers",
    landlineSummary: (count) => `${count} area codes: Cairo 02, Alexandria 03, Aswan 097, and the rest in the plan file`,
    serviceSummary: (count) => `Police 122, Ambulance 123, Fire 180, and ${count - 3} more: real numbers, none of them a person`,
    sourceLead: "Source, read on",
    notes: [
      ["Length and prefix together.", "Ten digits is right for a Cairo landline (0223456789) and one digit short for a mobile (0101234567), so the check counts before it judges. Prefixes move too: 10th of Ramadan was 015 and became 055 in 2017, which is why the plan carries its source and the date it was read."],
      ["Nothing is guessed.", "A missing digit could be missing anywhere, so the tool says the length is wrong and suggests nothing. A mobile typed without its 0 has exactly one fix, so it says what it is."],
      ["Service numbers are not people.", "122, 123 and 180 are real numbers and none of them can receive a message. The check names them instead of calling them invalid."],
      ["The tests came first.", "Every behaviour here has a test written before the code and watched to fail. The first failing run is kept in the repository."],
    ],
  },
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

const CHIPS = ["01012345678", "0223456789", "034567890", "1012345678", "0101234567", "٠١٢١٢٣٤٥٦٧٨", "122", "0554123456"];

// The area name in the language the page is showing: the plan carries both,
// because a Latin name inside an Arabic sentence reorders at phone width.
function areaLabel(result) {
  if (state.lang === "ar" && plan.areaNamesAr[result.code]) return plan.areaNamesAr[result.code];
  return result.area;
}

function reasonText(t, result) {
  switch (result.reasonKey) {
    case "empty":
      return t.badEmpty;
    case "not_digits":
      return t.badNotDigits(result.detail);
    case "service":
      return t.badService(result.detail);
    case "no_zero":
      return t.badNoZero;
    case "no_zero_at_all":
      return t.badNoZeroAtAll;
    case "mobile_length":
      return t.badMobileLength(result.actual);
    case "landline_length":
      return t.badLandlineLength(result.detail.replace(/^0/, ""), areaLabel(result), result.expected, result.actual);
    default:
      return t.badUnknown(result.actual, result.prefix);
  }
}

function render() {
  const t = words[state.lang];
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.title = `${t.title} · ${state.lang === "ar" ? "Egyptian phone numbers" : "مدقق أرقام الموبايل"}`;
  document.getElementById("title").textContent = t.title;
  document.getElementById("subtitle").textContent = t.subtitle;
  document.getElementById("lang").textContent = t.langButton;
  document.getElementById("try-heading").textContent = t.tryHeading;
  document.getElementById("plan-heading").textContent = t.planHeading;
  document.getElementById("th-kind").textContent = t.thKind;
  document.getElementById("th-prefix").textContent = t.thPrefix;
  document.getElementById("th-who").textContent = t.thWho;
  document.getElementById("notes-heading").textContent = t.notesHeading;
  document.getElementById("run-heading").textContent = t.runHeading;
  document.getElementById("run-note").textContent = t.runNote;
  document.getElementById("badge").textContent = t.footer;
  document.getElementById("number").placeholder = t.placeholder;

  const chips = document.getElementById("chips");
  chips.textContent = "";
  for (const example of CHIPS) {
    const button = el("button", "", example);
    button.type = "button";
    button.dir = "ltr";
    button.addEventListener("click", () => {
      document.getElementById("number").value = example;
      draw();
    });
    chips.append(button);
  }

  const rows = document.getElementById("plan-rows");
  rows.textContent = "";
  const mobileRow = el("tr");
  mobileRow.append(el("td", "", t.mobileRow));
  mobileRow.append(el("td", "n", Object.keys(plan.mobilePrefixes).map((prefix) => "0" + prefix).join(", ")));
  mobileRow.append(el("td", "", Object.values(plan.mobilePrefixes).join(", ")));
  rows.append(mobileRow);
  const landlineRow = el("tr");
  landlineRow.append(el("td", "", t.landlineRow));
  landlineRow.append(el("td", "n", "02 … 097"));
  landlineRow.append(el("td", "", t.landlineSummary(Object.keys(plan.areas).length)));
  rows.append(landlineRow);
  const serviceRow = el("tr");
  serviceRow.append(el("td", "", t.serviceRow));
  serviceRow.append(el("td", "n", "122, 123, 180"));
  serviceRow.append(el("td", "", t.serviceSummary(Object.keys(plan.service).length)));
  rows.append(serviceRow);

  const source = document.getElementById("source");
  source.textContent = `${plan.source}, read ${plan.read} · ${plan.url}`;
  if (plan.also) {
    let also = document.getElementById("source-also");
    if (!also) {
      also = el("p", "source");
      also.id = "source-also";
      source.after(also);
    }
    also.textContent = `${plan.also} · ${plan.alsoUrl}`;
  }

  const notes = document.getElementById("notes");
  notes.textContent = "";
  for (const [head, body] of t.notes) {
    const item = el("li");
    item.append(el("b", "", head), document.createTextNode(` ${body}`));
    notes.append(item);
  }

  draw();
}

function draw() {
  const t = words[state.lang];
  const typed = document.getElementById("number").value;
  const result = validate(typed);
  const box = document.getElementById("verdict");
  box.textContent = "";
  box.className = result.ok ? "" : "bad";
  const headline = el("p", "headline");
  headline.textContent = result.ok
    ? result.kind === "mobile"
      ? t.okMobile(result.operator)
      : t.okLandline(areaLabel(result))
    : reasonText(t, result);
  box.append(headline);
  if (result.ok) {
    for (const [label, value] of [
      [t.national, result.national],
      [t.international, result.e164],
      [t.formatted, result.formatted],
    ]) {
      const line = el("p", "line");
      line.append(document.createTextNode(`${label}: `), el("span", "num", value));
      box.append(line);
    }
  } else if (result.suggested) {
    const line = el("p", "");
    line.id = "suggest";
    const button = el("button", "", `${t.suggest} ${result.suggested}`);
    button.type = "button";
    button.dir = "ltr";
    button.addEventListener("click", () => {
      document.getElementById("number").value = result.suggested;
      draw();
    });
    line.append(button);
    box.append(line);
  }
}

document.getElementById("number").addEventListener("input", draw);
document.getElementById("lang").addEventListener("click", () => {
  state.lang = state.lang === "ar" ? "en" : "ar";
  history.replaceState(null, "", state.lang === "en" ? "#en" : "#");
  render();
  document.getElementById("lang").focus();
});

const requested = new URLSearchParams(location.search).get("n");
document.getElementById("number").value = requested || "01012345678";

render();
