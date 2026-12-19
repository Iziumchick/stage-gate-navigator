import { test, expect } from '@playwright/test';

test('verified reviewer changes views without changing accounts', async ({page}) => {
  await page.route('**/api/**', route => {
    const path = new URL(route.request().url()).pathname;
    if(path==='/api/auth/me')return route.fulfill({json:{id:23,name:'Prüfung',role:'student',review:true}});
    if(path==='/api/imports')return route.fulfill({json:[{id:77,status:'success'}]});
    return route.fulfill({status:404,json:{detail:'Test'}});
  });
  await page.goto('/');
  const catalog=page.waitForRequest('**/api/programs/wi/catalog');
  await page.getByRole('button',{name:'Zur Administration'}).click();
  await catalog;
  const dashboard=page.waitForRequest('**/api/imports/77/dashboard*');
  await page.getByRole('button',{name:'Zur Studienansicht'}).click();
  expect(new URL((await dashboard).url()).searchParams.get('start_term')).toBe('WiSe 2024/25');
});
