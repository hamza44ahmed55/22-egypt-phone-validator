// The page carries its own copy of the rules so it can run without the tool, so
// it is held to the same answers as tests/test_validate.py.
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");

let passed = 0;

function check(name, run) {
  try {
    run();
    passed += 1;
  } catch (error) {
    console.error(`FAIL ${name}`);
    console.error(error.message);
    process.exitCode = 1;
  }
}

(async () => {
  const { plan } = await import("../docs/plan.js");
  const { normalise, validate } = await import("../docs/validate.js");

  check("spaces, dashes and brackets come out", () => {
    assert.equal(normalise("0101 234-5678"), "01012345678");
    assert.equal(normalise("(02) 2345 6789"), "0223456789");
  });

  check("Arabic-Indic and Persian digits are read", () => {
    assert.equal(normalise("٠١٠١٢٣٤٥٦٧٨"), "01012345678");
    assert.equal(normalise("۰۱۰۱۲۳۴۵۶۷۸"), "01012345678");
  });

  check("the country code becomes the national number", () => {
    assert.equal(normalise("+20 101 234 5678"), "01012345678");
    assert.equal(normalise("00201012345678"), "01012345678");
    assert.equal(normalise("201012345678"), "01012345678");
  });

  check("each mobile prefix names its operator", () => {
    assert.equal(validate("01012345678").operator, "Vodafone");
    assert.equal(validate("01112345678").operator, "Etisalat");
    assert.equal(validate("01212345678").operator, "Orange");
    assert.equal(validate("01512345678").operator, "We");
  });

  check("a landline with the country code keeps all its digits", () => {
    assert.equal(normalise("+20 3 456 7890"), "034567890");
    assert.equal(validate("+20 3 456 7890").area, "Alexandria");
  });

  check("the offending characters are shown in the order typed", () => {
    assert.equal(validate("01012345678 ext 5").detail, "ext");
  });

  check("a mobile is formatted the way it is written", () => {
    const result = validate("01012345678");
    assert.equal(result.formatted, "0101 234 5678");
    assert.equal(result.e164, "+201012345678");
  });

  check("Cairo is an eight digit subscriber number", () => {
    const result = validate("0223456789");
    assert.ok(result.ok);
    assert.equal(result.area, "Cairo, Giza and Qalyubia");
    assert.equal(result.formatted, "02 2345 6789");
  });

  check("Alexandria has seven", () => {
    assert.equal(validate("034567890").formatted, "03 456 7890");
  });

  check("ten digits is a Cairo landline and a mobile one digit short", () => {
    assert.equal(validate("0223456789").kind, "landline");
    assert.equal(validate("0101234567").reasonKey, "mobile_length");
  });

  check("015 is a mobile prefix and no longer an area code", () => {
    assert.equal(validate("0151234567").reasonKey, "mobile_length");
    assert.equal(validate("01512345678").kind, "mobile");
  });

  check("a Sharqia number is ten digits, not eleven", () => {
    const good = validate("0554123456");
    assert.ok(good.ok);
    assert.equal(good.kind, "landline");
    assert.equal(good.formatted, "055 412 3456");
    const long = validate("05541234567");
    assert.equal(long.reasonKey, "landline_length");
    assert.equal(long.expected, 10);
    assert.equal(long.actual, 11);
  });

  check("a mobile without its zero is corrected, once", () => {
    const result = validate("1012345678");
    assert.equal(result.reasonKey, "no_zero");
    assert.equal(result.suggested, "01012345678");
  });

  check("a mobile one digit short is told the length and not given a guess", () => {
    const result = validate("0101234567");
    assert.equal(result.reasonKey, "mobile_length");
    assert.equal(result.actual, 10);
    assert.equal(result.suggested, undefined);
  });

  check("a service number is named", () => {
    const result = validate("122");
    assert.equal(result.kind, "service");
    assert.equal(result.detail, "Police");
  });

  check("letters are refused with what they are", () => {
    const result = validate("0101234567a");
    assert.equal(result.reasonKey, "not_digits");
    assert.equal(result.detail, "a");
  });

  check("an empty field is refused", () => {
    assert.equal(validate("").reasonKey, "empty");
  });

  check("a Cairo number of the wrong length says how long it should be", () => {
    const result = validate("022345678");
    assert.equal(result.reasonKey, "landline_length");
    assert.equal(result.expected, 10);
    assert.equal(result.actual, 9);
  });

  check("the page's plan matches the tool's", () => {
    const python = fs.readFileSync(path.join(__dirname, "..", "phonecheck", "plan.py"), "utf8");
    const serviceBlock = python.slice(python.indexOf("SERVICE_NUMBERS"), python.indexOf("def mobile_operator"));
    for (const prefix of Object.keys(plan.mobilePrefixes)) {
      assert.ok(python.includes(`"${prefix}":`), `mobile prefix ${prefix} missing from plan.py`);
    }
    for (const code of Object.keys(plan.areas)) {
      assert.ok(python.includes(`"${code}":`), `area ${code} missing from plan.py`);
    }
    for (const number of Object.keys(plan.service)) {
      assert.ok(serviceBlock.includes(`"${number}":`), `service number ${number} missing from plan.py`);
    }
  });

  if (process.exitCode) {
    console.error(`browser engine: ${passed} checks passed, some failed`);
  } else {
    console.log(`browser engine: ${passed} checks passed`);
  }
})();
