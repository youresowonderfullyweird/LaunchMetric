import React from 'react';
import {render,cleanup} from '@testing-library/react';
import {afterEach,test,expect} from 'vitest';
import {axe} from 'jest-axe';
import {SliderField,AccessibleChart,LiveRegion,AccessibilitySettings} from './accessibility';
afterEach(cleanup);
test('slider accessibility',async()=>{const {container}=render(<SliderField label="Price" value={10} min={1} max={100} step={1} format={v=>`${v} rupees`} onChange={()=>{}} onCommit={()=>{}}/>);expect((await axe(container)).violations).toEqual([])});
test('chart accessibility',async()=>{const {container}=render(<AccessibleChart title="Revenue" data={[{month:1,revenue:10}]}><p>Revenue 10</p></AccessibleChart>);expect((await axe(container)).violations).toEqual([])});
test('settings and live region',async()=>{const {container}=render(<><AccessibilitySettings/><LiveRegion>Simulation updated</LiveRegion></>);expect((await axe(container)).violations).toEqual([])});
