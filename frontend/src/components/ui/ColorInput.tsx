import {Input} from './Input';

export function ColorInput({value, onChange}: {value: string; onChange: (value: string) => void}) {
  return <Input value={value} onChange={(event) => onChange(event.target.value)} placeholder="#ffffff or rgba(...)" />;
}

