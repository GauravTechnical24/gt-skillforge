# AGENTS.md (Express)
Stack: Express 5 · Node LTS · validation (zod or similar) · helmet
Commands: `npm ci` · `npm run lint` · `npm test`
Rules: async handlers can throw (Express 5 forwards rejections); one error middleware; validate body, params and query; rate limit auth routes; never trust `req.ip` without `trust proxy` set correctly.
Skills to use: express, express-auth-security.
