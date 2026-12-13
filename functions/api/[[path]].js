import { handle } from '../../production/api.js';
export const onRequest = context => handle(context.request, context.env);
