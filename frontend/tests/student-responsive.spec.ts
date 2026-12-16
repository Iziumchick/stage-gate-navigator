import { test, expect } from './fixtures';

test.use({ hasTouch: true, viewport: { width: 390, height: 844 } });

test('touch planning and section choice survive a desktop resize', async ({page}) => {
  const module = {id:'os', title:'Betriebssysteme', short_title:'OS', required_ects:5,
    actual_ects:null, grade:null, status:'unknown', source:null,
    admission:{status:'available',reason:'Verfügbar'}, semester_offered:true};
  await page.route('**/api/auth/me', route => route.fulfill({status:401,json:{detail:'Bitte anmelden.'}}));
  await page.route('**/api/demo/wi/examples/*', route => route.fulfill({json:{
    demo:true,import_id:null,program:'Wirtschaftsinformatik',supported:true,official_credits:91,
    official_grade:null,spo_version:'SPO 2023',curriculum_edition:'wi_bsc_2023',example_start_term:'WiSe 2024/25',
    example_term:'WiSe 2026/27',unmatched_groups:[],stages:[
      {id:'abschnitt_1',title:'Abschnitt 1',modules:[{...module,id:'hw',title:'Hardware',short_title:'HW',status:'passed'}]},
      {id:'abschnitt_2',title:'Abschnitt 2',modules:[module]},
      {id:'abschnitt_3',title:'Abschnitt 3',modules:[]},
    ]}}));
  await page.goto('/');
  const demo = page.getByRole('link',{name:'Demo ohne Anmeldung ansehen'});
  await expect(demo).toBeInViewport();
  await demo.tap();
  await page.getByRole('link',{name:'Module',exact:true}).tap();
  const first = page.getByTestId('study-stage-abschnitt_1');
  const second = page.getByTestId('study-stage-abschnitt_2');
  await expect(first).toBeHidden();
  await second.locator('[data-module-id="os"]').tap();
  await page.getByRole('button',{name:'Zum aktuellen Semester hinzufügen'}).tap();
  await page.getByLabel('Details schließen').tap();
  await page.getByRole('button',{name:'Abschnitt 1',exact:true}).tap();
  await expect(first).toBeVisible();
  await expect(second).toBeHidden();
  for(const width of [1280,1920,3840,1024,768,320]){
    await page.setViewportSize({width,height:844});
    await expect(first).toBeVisible();
    await expect(second).toBeVisible({visible:width>=1280});
    await expect(page.locator('[data-planned-module="os"]')).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  }
});

test('phone shows study details before upload without horizontal scrolling',async({page})=>{
  await page.route('**/api/imports', route=>route.fulfill({json:[]}));
  await page.goto('/?preview=welcome');
  const programme=page.getByLabel('Studiengang',{exact:true});
  await programme.selectOption('Wirtschaftsinformatik (B.Sc.)');
  await page.getByLabel('Studienbeginn',{exact:true}).selectOption('WiSe 2023/24');
  const upload=page.getByText('Leistungen aus HISinOne hochladen',{exact:true});
  await expect(upload).toBeVisible();
  expect((await upload.boundingBox())!.y).toBeGreaterThan((await programme.boundingBox())!.y);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(390);
});
