# Examples of security regression tests

The shape of the tests that `METHOD.md` step 7 asks for: one test per finding, failing before the fix and passing after it. The examples are TypeScript with a generic `api` helper and `expect`; write the same checks in the project's own language and test tool. What each rule file's tests must prove is in its "Tests" section.

Use test fixtures only: test users, a test database, no real secrets (OP-5).

```typescript
describe("authentication (AUTH)", () => {
  it("rejects a request without a session", async () => {
    const res = await api.get("/api/protected");
    expect(res.status).toBe(401);
  });

  it("rejects an expired token", async () => {
    const res = await api.get("/api/protected", {
      headers: { Authorization: `Bearer ${expiredToken}` },
    });
    expect(res.status).toBe(401);
  });
});

describe("object-level access (AUTHZ-3)", () => {
  it("does not let user A read user B's record", async () => {
    const res = await api.get(`/api/orders/${orderOfUserB.id}`, {
      headers: { Authorization: `Bearer ${userAToken}` },
    });
    expect(res.status).toBe(403);
    expect(JSON.stringify(res.body)).not.toContain(orderOfUserB.secretField);
  });
});

describe("field-level access (AUTHZ-4)", () => {
  it("ignores privileged fields in an update body", async () => {
    await api.post("/api/profile", { name: "x", role: "admin" }, asUser(userA));
    const user = await db.user.find(userA.id);
    expect(user.role).toBe("user");
  });
});

describe("SQL injection (INJ-1)", () => {
  const inputs = ["' OR '1'='1'--", "') OR 1=1--", "' UNION SELECT null,null,null--"];
  for (const input of inputs) {
    it(`treats ${input} as plain data`, async () => {
      const res = await api.post("/api/login", { username: input, password: "x" });
      expect(res.status).toBe(401);
      expect(JSON.stringify(res.body)).not.toMatch(/sql|syntax|postgres|mysql/i);
    });
  }
});

describe("script in pages (INJ-5)", () => {
  it("returns stored input encoded", async () => {
    const payload = '<img src=x onerror=alert(1)>';
    await api.post("/api/comments", { text: payload }, asUser(userA));
    const html = await api.getText("/comments");
    expect(html).not.toContain(payload);
    expect(html).toContain("&lt;img");
  });
});

describe("rate limit (BRUTE-1, BRUTE-8)", () => {
  it("answers 429 with Retry-After after the limit", async () => {
    const tries = Array.from({ length: 20 }, () =>
      api.post("/api/login", { username: "a@example.com", password: "wrong" }));
    const limited = (await Promise.all(tries)).filter((r) => r.status === 429);
    expect(limited.length).toBeGreaterThan(0);
    expect(limited[0].headers["retry-after"]).toBeDefined();
  });
});

describe("webhook (PAY-2, REPLAY-3)", () => {
  it("rejects a bad signature", async () => {
    const res = await api.post("/webhooks/payment", event, { headers: { signature: "bad" } });
    expect(res.status).toBe(400);
  });

  it("processes a repeated event once", async () => {
    await api.post("/webhooks/payment", event, signed(event));
    await api.post("/webhooks/payment", event, signed(event));
    expect(await db.payment.count({ eventId: event.id })).toBe(1);
  });
});

describe("wallet sign-in (WEB3-3)", () => {
  it("rejects a nonce that was already used", async () => {
    const { message, signature } = await signInMessageFor(testWallet);
    expect((await api.post("/auth/verify", { message, signature })).status).toBe(200);
    expect((await api.post("/auth/verify", { message, signature })).status).toBe(401);
  });
});
```

A common layout is one file per rule family in the project's test folder, for example `tests/security/auth.test.ts`, `access-control.test.ts`, `injection.test.ts`, `ssrf.test.ts`, `sessions.test.ts`, `rate-limit.test.ts`, `webhooks.test.ts`, `headers.test.ts`. Follow the project's existing test layout when it has one.
