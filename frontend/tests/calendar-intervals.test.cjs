const test = require("node:test");
const assert = require("node:assert/strict");
const { clipToHour, clock, displayEnd, minuteWindow } = require("../js/calendar-intervals.js");
const date = "2026-12-21";
const stamp = t => date + "T" + t + ":00+03:00";
const interval = (start, end, status) => ({ starts_at: stamp(start), ends_at: stamp(end), status });

test("11:30 appointment retains its exact boundary in the 11:00 cell", () => {
    const segments = clipToHour([
        interval("09:15", "11:30", "AVAILABLE"),
        interval("11:30", "12:00", "BUSY"),
        interval("12:00", "12:45", "AVAILABLE")
    ], stamp("11:00"));
    assert.deepEqual(segments.map(s => [clock(s.start), clock(s.end), s.status]), [
        ["11:00", "11:30", "AVAILABLE"], ["11:30", "12:00", "BUSY"]
    ]);
    assert.deepEqual(minuteWindow(segments[0], 30, 10), { start: "11:00", end: "11:30" });
});

test("opening and closing minutes are clipped, not treated as whole hours", () => {
    const intervals = [interval("09:00", "09:15", "CLOSED"),
        interval("09:15", "12:45", "AVAILABLE"), interval("12:45", "13:00", "CLOSED")];
    const morning = clipToHour(intervals, stamp("09:00"));
    const noon = clipToHour(intervals, stamp("12:00"));
    assert.deepEqual(morning.map(s => [clock(s.start), clock(s.end), s.status]),
        [["09:00", "09:15", "CLOSED"], ["09:15", "10:00", "AVAILABLE"]]);
    assert.deepEqual(minuteWindow(noon[0], 30, 10), { start: "12:00", end: "12:30" });
    assert.equal(noon[1].status, "CLOSED");
});

test("a short AVAILABLE portion cannot seed a subminimum appointment", () => {
    const [segment] = clipToHour([interval("11:55", "12:00", "AVAILABLE")], stamp("11:00"));
    assert.equal(minuteWindow(segment, 30, 10), null);
});

test("second boundary rounds inward and midnight does not leak into next day", () => {
    const segment = { start: Date.parse(date + "T11:30:19+03:00"), end: Date.parse(date + "T11:45:41+03:00") };
    assert.deepEqual(minuteWindow(segment, 30, 10), { start: "11:31", end: "11:45" });
    const midnight = { start: Date.parse(stamp("23:40")), end: Date.parse("2026-12-22T00:00:00+03:00") };
    assert.equal(displayEnd(midnight.end), "24:00");
    assert.deepEqual(minuteWindow(midnight, 30, 10), { start: "23:40", end: "23:59" });
});
