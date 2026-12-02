import { HeartHandshake, Lightbulb, PartyPopper, ThumbsUp } from 'lucide-react';

/** The four announcement reactions, in display order (names match the API). */
export const REACTIONS = [
  { name: 'like', Icon: ThumbsUp, label: 'Like' },
  { name: 'celebrate', Icon: PartyPopper, label: 'Celebrate' },
  { name: 'support', Icon: HeartHandshake, label: 'Support' },
  { name: 'insightful', Icon: Lightbulb, label: 'Insightful' },
];

export const reactionByName = (name) => REACTIONS.find((reaction) => reaction.name === name);
