import { expect, test } from '@playwright/test';

type TestRecognition = {
  lang: string;
  emit: (transcript: string) => void;
};

type TestWindow = Window & {
  __ultronRecognition?: TestRecognition;
};

test('voice commands require review before an action is sent', async ({ page }) => {
  page.on('pageerror', (error) => console.log(`Page error: ${error.message}`));
  page.on('console', (message) => {
    if (message.type() === 'error') console.log(`Browser console: ${message.text()}`);
  });

  await page.addInitScript(() => {
    class FakeRecognition {
      lang = '';
      continuous = false;
      interimResults = false;
      onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null = null;
      onerror: ((event: { error: string }) => void) | null = null;
      onend: (() => void) | null = null;

      start() {
        (window as Window & { __ultronRecognition?: FakeRecognition }).__ultronRecognition = this;
      }

      stop() {
        this.onend?.();
      }

      emit(transcript: string) {
        this.onresult?.({ results: [[{ transcript }]] });
      }
    }

    for (const name of ['SpeechRecognition', 'webkitSpeechRecognition']) {
      Object.defineProperty(window, name, { configurable: true, value: FakeRecognition });
    }
  });

  const actionCalls: string[] = [];
  await page.route('http://localhost:5100/api/ultron/**', async (route) => {
    if (route.request().url().endsWith('/status')) {
      await route.fulfill({ json: { name: 'Ultron', available_actions: [] } });
      return;
    }

    const body = route.request().postDataJSON() as { action: string };
    actionCalls.push(body.action);
    await route.fulfill({ json: { ok: true, system: 'Test system', uptime: 'up 1 minute' } });
  });

  await page.goto('/ultron');
  await page.getByRole('button', { name: 'Start voice command' }).click();
  await expect(page.locator('#voice-status')).toContainText('Listening once');
  await expect.poll(() => page.evaluate(() => (window as TestWindow).__ultronRecognition?.lang)).toBe('mr-IN');
  await page.evaluate(() => {
    (window as TestWindow).__ultronRecognition?.emit('स्थिती दाखव');
  });

  await expect(page.locator('#command')).toHaveValue('स्थिती दाखव');
  expect(actionCalls).toEqual([]);

  await page.getByRole('button', { name: 'Send' }).click();
  await expect(page.getByText(/Test system/)).toBeVisible();
  expect(actionCalls).toEqual(['system_status']);
});
