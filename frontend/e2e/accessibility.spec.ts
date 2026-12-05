import {test,expect} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
test('input keyboard and accessibility',async({page})=>{await page.goto('/');await page.keyboard.press('Tab');await expect(page.getByText('Skip to main content')).toBeFocused();await page.keyboard.press('Enter');expect((await new AxeBuilder({page}).analyze()).violations).toEqual([])});
