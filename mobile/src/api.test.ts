import { feliratkozas, rendezvenyek, API_CIM } from "./api";

const valasz = (body: unknown, status = 200) =>
  Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) } as Response);

describe("nyilvános API kliens (REQ-403, REQ-404)", () => {
  afterEach(() => jest.restoreAllMocks());

  it("a közelgő rendezvényeket kéri, campusszűréssel", async () => {
    const f = jest.spyOn(global, "fetch").mockImplementation(() => valasz([]));
    await rendezvenyek([1, 3], new Date("2027-05-01T08:00:00Z"));
    expect(f).toHaveBeenCalledWith(
      `${API_CIM}/api/public/events?tol=2027-05-01T08%3A00%3A00.000Z&campus=1&campus=3`,
      expect.objectContaining({ headers: expect.objectContaining({ Accept: "application/json" }) }),
    );
  });

  it("a feliratkozás a tokent a kérés törzsében küldi, nem az URL-ben", async () => {
    const f = jest.spyOn(global, "fetch").mockImplementation(() => valasz(undefined, 204));
    await feliratkozas("ExponentPushToken[abcdefghij12]", 7);
    const [url, init] = f.mock.calls[0];
    expect(url).toBe(`${API_CIM}/api/public/push-feliratkozasok`);
    expect(JSON.parse(String(init?.body))).toEqual({ token: "ExponentPushToken[abcdefghij12]", rendezveny_id: 7 });
  });

  it("szerverhibánál érthető hibát dob", async () => {
    jest.spyOn(global, "fetch").mockImplementation(() => valasz({}, 503));
    await expect(rendezvenyek()).rejects.toThrow("A szerver hibával válaszolt (503).");
  });
});
