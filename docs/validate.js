// The same rules as phonecheck/validate.py, returning a reason key instead of a
// sentence so the page can say it in the visitor's language.
import { plan } from "./plan.js";

const ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩";
const PERSIAN = "۰۱۲۳۴۵۶۷۸۹";

export function normalise(text) {
  let cleaned = String(text ?? "")
    .replace(/[٠-٩]/g, (character) => String(ARABIC_INDIC.indexOf(character)))
    .replace(/[۰-۹]/g, (character) => String(PERSIAN.indexOf(character)))
    .trim()
    .replace(/[\s\-.()[\]/]+/g, "");
  if (cleaned.startsWith("+")) cleaned = cleaned.slice(1);
  if (cleaned.startsWith("00")) cleaned = cleaned.slice(2);
  if (cleaned.startsWith("20") && cleaned.length >= 10) {
    cleaned = cleaned.slice(2);
    if (!cleaned.startsWith("0")) cleaned = "0" + cleaned;
  }
  return cleaned;
}

export function validate(text) {
  const national = normalise(text);
  if (!national) return { ok: false, kind: "invalid", national, reasonKey: "empty" };
  if (!/^\d+$/.test(national)) {
    const offending = national.split("").filter((character, index, all) => !/\d/.test(character) && all.indexOf(character) === index).join("");
    return { ok: false, kind: "invalid", national, reasonKey: "not_digits", detail: offending };
  }
  if (plan.service[national]) {
    return { ok: false, kind: "service", national, reasonKey: "service", detail: plan.service[national] };
  }
  if (national.length === plan.mobileLength && national.startsWith("0")) {
    const operator = plan.mobilePrefixes[national.slice(1, 3)];
    if (operator) {
      return {
        ok: true,
        kind: "mobile",
        national,
        e164: `+${plan.countryCode}${national.slice(1)}`,
        formatted: `${national.slice(0, 4)} ${national.slice(4, 7)} ${national.slice(7)}`,
        operator,
      };
    }
  }
  if (national.startsWith("0")) {
    const codes = Object.keys(plan.areas).sort((a, b) => b.length - a.length);
    for (const code of codes) {
      if (!national.slice(1).startsWith(code)) continue;
      const [name, digits] = plan.areas[code];
      const expected = 1 + code.length + digits;
      if (national.length !== expected) {
        return {
          ok: false,
          kind: "invalid",
          national,
          reasonKey: "landline_length",
          detail: `0${code}`,
          code,
          area: name,
          expected,
          actual: national.length,
        };
      }
      const subscriber = national.slice(1 + code.length);
      return {
        ok: true,
        kind: "landline",
        national,
        e164: `+${plan.countryCode}${national.slice(1)}`,
        formatted: `0${code} ${subscriber.slice(0, -4)} ${subscriber.slice(-4)}`,
        code,
        area: name,
      };
    }
  }
  if (!national.startsWith("0")) {
    if (national.length === plan.mobileLength - 1 && plan.mobilePrefixes[national.slice(0, 2)]) {
      return { ok: false, kind: "invalid", national, reasonKey: "no_zero", suggested: "0" + national };
    }
    return { ok: false, kind: "invalid", national, reasonKey: "no_zero_at_all" };
  }
  if (national.startsWith("01") && plan.mobilePrefixes[national.slice(1, 3)] && national.length !== plan.mobileLength) {
    return { ok: false, kind: "invalid", national, reasonKey: "mobile_length", actual: national.length };
  }
  return { ok: false, kind: "invalid", national, reasonKey: "unknown", actual: national.length, prefix: national.slice(0, 3) };
}
