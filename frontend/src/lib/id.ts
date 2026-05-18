import {nanoid} from 'nanoid';

export const localId = (prefix: string) => `${prefix}_${nanoid(8)}`;

