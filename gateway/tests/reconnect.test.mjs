import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';
import test from 'node:test';
import { WhatsAppGateway } from '../src/gateway.mjs';

function fixture(timeout = 200) {
  const gateway = new WhatsAppGateway({ store: {}, connectionTimeoutMs: timeout });
  const tenant = 'reconnect.integration.test';
  const calls = [];
  const socket = {
    onWhatsApp: async jid => [{ jid, exists: true }],
    sendMessage: async (_jid, part) => {
      assert.equal(gateway.status(tenant).connected, true);
      calls.push(part);
      return { key: { id: `synthetic-${calls.length}` } };
    },
  };
  const open = () => {
    gateway.sessions.set(tenant, { socket });
    gateway.setStatus(tenant, 'Connected', { connected: true });
  };
  return { gateway, tenant, socket, calls, open };
}

test('delivery waits for asynchronous reconnect and sends each part once', async () => {
  const { gateway, tenant, socket, calls, open } = fixture();
  gateway.connect = async () => {
    gateway.sessions.set(tenant, { socket });
    gateway.setStatus(tenant, 'Connecting', { connected: false });
    setTimeout(open, 20);
    return gateway.status(tenant);
  };
  const pending = gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', [
    { filename: 'fixture.pdf', content: Buffer.from('%PDF-1.7\nsynthetic') },
  ]);
  await delay(5);
  assert.equal(calls.length, 0);
  assert.deepEqual(await pending, ['synthetic-1', 'synthetic-2']);
  assert.equal(calls.length, 2);
  assert.equal(gateway.connectionEvents.eventNames().length, 0);
});

test('already-connected delivery does not start another connection', async () => {
  const { gateway, tenant, calls, open } = fixture();
  open();
  gateway.connect = async () => assert.fail('unnecessary reconnect');
  await gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []);
  assert.equal(calls.length, 1);
});

test('connection that opens before wait subscription is not missed', async () => {
  const { gateway, tenant, calls, open } = fixture();
  gateway.connect = async () => open();
  await gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []);
  assert.equal(calls.length, 1);
  assert.equal(gateway.connectionEvents.eventNames().length, 0);
});

test('reconnect timeout sends nothing and removes its listener', async () => {
  const { gateway, tenant, calls } = fixture(20);
  gateway.connect = async () => gateway.setStatus(tenant, 'Connecting', { connected: false });
  await assert.rejects(gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []), /connection timed out/);
  assert.equal(calls.length, 0);
  assert.equal(gateway.connectionEvents.eventNames().length, 0);
});

for (const status of ['QR Ready', 'Authentication expired', 'Disconnected', 'Error']) {
  test(`${status} fails without sending or retaining a listener`, async () => {
    const { gateway, tenant, calls } = fixture();
    gateway.connect = async () => gateway.setStatus(tenant, status, { connected: false });
    await assert.rejects(gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []), /needs reconnection/);
    assert.equal(calls.length, 0);
    assert.equal(gateway.connectionEvents.eventNames().length, 0);
  });
}

test('another tenant opening cannot release this tenant delivery', async () => {
  const { gateway, tenant, calls } = fixture(20);
  gateway.connect = async () => {
    gateway.setStatus(tenant, 'Connecting', { connected: false });
    gateway.setStatus('other.integration.test', 'Connected', { connected: true });
  };
  await assert.rejects(gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []), /connection timed out/);
  assert.equal(calls.length, 0);
});

test('handshake setup failure sends nothing and leaves no waiter', async () => {
  const { gateway, tenant, calls } = fixture();
  gateway.connect = async () => { throw new Error('Synthetic setup failure'); };
  await assert.rejects(gateway.sendBaileys(tenant, '+12025550187', 'Synthetic text', []), /Synthetic setup failure/);
  assert.equal(calls.length, 0);
  assert.equal(gateway.connectionEvents.eventNames().length, 0);
});
