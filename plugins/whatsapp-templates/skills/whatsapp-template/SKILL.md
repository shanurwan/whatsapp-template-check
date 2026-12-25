---
name: whatsapp-template
description: Use before writing, changing or submitting any WhatsApp message template, and when a template was rejected or moved to another category.
---

# Write a WhatsApp template

A hook checks lengths, variables and buttons when you submit. Your job is the part code can't decide: the category and the wording.

## 1. Choose the category from what the message does

Ignore the category the user asks for until you have done this. "It's about their order" and "they asked for it" don't make a message utility.

1. Does it carry a one-time code? Use AUTHENTICATION. Meta writes the text: leave out the brand name, emoji, links and your own wording.
2. Does any part of it do one of these? Use MARKETING, even if the rest is about an order or account.
   - offers a discount, credit, gift, upgrade or pre-approval
   - asks the customer to renew or upgrade, or to come back to a cart, a loan application or anything else they haven't bought yet
   - announces a product, place, event, feature or item in stock, including alerts the customer asked for
   - greets, thanks or introduces, with no order or request behind it
   - asks for general feedback that isn't about one named order or visit
3. Is it about something the customer already has or did, such as an order, refund, bill, booking, account, warranty, recall or opt-out? Use UTILITY. This includes asking them to act so that what they already have keeps working: pay a bill, top up before a balance runs out, or upload a photo to finish setting up an account.
4. Still unclear? Use MARKETING. Meta treats unclear templates as marketing.

Asking for money doesn't decide it. A bill or a low balance on a current plan is utility. A request to renew a subscription that is ending is marketing.

When the user asked for utility and step 2 applies, either submit it as MARKETING or remove the marketing part and submit the rest as UTILITY. Say which you did and why.

## 2. Keep these out of the text

- Requests for full card, account or ID numbers, or for documents that show them. Ask the customer to finish the step on a secure page, without asking for the number or document in the message.
- Threats of legal action, or of making a debt public.

## 3. Submit, then report

If the hook blocks the template, fix what it lists and submit again. Then tell the user the category, what you changed from their request, and which example values are placeholders.

Sources: Meta's [categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization/), [review](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review/) and [components](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components/) pages.
