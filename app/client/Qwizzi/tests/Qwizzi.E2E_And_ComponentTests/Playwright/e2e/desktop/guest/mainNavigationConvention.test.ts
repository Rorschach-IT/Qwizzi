import { test, expect } from '@playwright/test';

test('Home page and shows all guest content', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveURL('/');
  await expect(page.getByText('Curiosity looks good on you.')).toBeVisible();

  await page
    .getByRole('navigation', { name: 'Main navigation' })
    .getByRole('link', { name: 'Browse' })
    .click();
  await expect(page).toHaveURL('/browse');
  await expect(page.getByText('Find something fascinating.')).toBeVisible();

  await page
    .getByRole('banner')
    .getByRole('link', { name: 'Qwizzi home' })
    .click();
  await expect(page).toHaveURL('/');
  await expect(
    page.getByText(
      'Discover quizzes, challenge yourself, and turn the things you love into something you know.',
    ),
  ).toBeVisible();

  await page.getByRole('link', { name: 'Explore quizzes' }).first().click();
  await expect(page).toHaveURL('/browse');
  await expect(page.getByText('Find something fascinating.')).toBeVisible();

  await page
    .getByRole('navigation', { name: 'Footer navigation' })
    .getByRole('link', { name: 'Home' })
    .click();
  await expect(page).toHaveURL('/');
  await expect(page.getByText('Curiosity looks good on you.')).toBeVisible();

  await page
    .getByRole('region', { name: 'What you can do with Qwizzi' })
    .getByRole('link', { name: 'Explore quizzes' })
    .click();
  await expect(page).toHaveURL('/browse');
  await expect(page.getByText('Find something fascinating.')).toBeVisible();
});
