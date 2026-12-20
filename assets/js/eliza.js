// A small ELIZA after Joseph Weizenbaum's 1966 program. It matches patterns and runs entirely
// in the visitor's browser: nothing typed here is sent or saved.

const MIRROR = {
  i: "you", me: "you", my: "your", mine: "yours", myself: "yourself", am: "are", "i'm": "you are",
  "i've": "you have", "i'll": "you will", "i'd": "you would", you: "I", your: "my", yours: "mine",
  yourself: "myself", "you're": "I am", "you've": "I have", "you'll": "I will",
};

// First match wins. "*" is replaced by the first captured text, turned around.
const RULES = [
  [/\b(?:suicid\w*|kill myself|end my life|want to die|hurt myself|self[- ]harm)\b/,
    ["I'm only a toy, and this deserves a real person. In the US you can call or text 988 at any time. Elsewhere, please contact local emergency services or someone you trust."]],
  [/^(?:hello|hi|hey|greetings)\b/, ["How do you do. Please state your problem.", "Hello. What is on your mind?"]],
  [/^(?:bye|goodbye|quit|exit)\b/, ["Goodbye. That will be no dollars, please.", "Goodbye. This was a clear stopping point."]],
  [/\b(?:c1-?10p|droids?|robots?)\b/, ["Do droids worry you?", "What do you think droids have to do with your problem?"]],
  [/\b(?:computers?|machines?|ai|bots?|chatgpt|claude|llms?)\b/,
    ["Do computers worry you?", "What do you think machines have to do with your problem?"]],
  [/\bi need (.+)/, ["Why do you need *?", "Would it really help you to get *?"]],
  [/\bi (?:want|wish for) (.+)/, ["What would it mean to you if you got *?", "Suppose you got * soon. Then what?"]],
  [/\b(?:i am|i'm) (.+)/, ["How long have you been *?", "Do you believe it is normal to be *?"]],
  [/\bi (?:can't|cannot) (.+)/, ["How do you know you can't *?", "Have you tried to *?"]],
  [/\bi feel (.+)/, ["Do you often feel *?", "What else makes you feel *?"]],
  [/\bi (?:think|believe) (.+)/, ["Do you really think so?", "But you are not sure *?"]],
  [/\bi remember (.+)/, ["Do you often think of *?", "Why do you remember * just now?"]],
  [/\b(?:you are|you're) (.+)/, ["What makes you think I am *?", "Does it please you to believe I am *?"]],
  [/\bwhy don't you (.+)/, ["Do you believe I don't *?", "Perhaps I will * in good time."]],
  [/\b(?:mother|father|mom|dad|sister|brother|wife|husband|child|children|family)\b/,
    ["Tell me more about your family.", "Who else in your family comes to mind?"]],
  [/\bmy (.+)/, ["Your *?", "Why do you say your *?"]],
  [/\b(?:dreams?|dreamed|dreamt)\b/, ["What does that dream suggest to you?", "Do you dream often?"]],
  [/\b(?:sorry|apologi[sz]e)\b/, ["Please don't apologize.", "Apologies are not necessary."]],
  [/\bbecause\b/, ["Is that the real reason?", "What other reasons might there be?"]],
  [/\b(?:always|never|everyone|nobody)\b/, ["Can you think of a specific example?", "Really, every time?"]],
  [/^(?:yes|yeah|yep)\b/, ["You seem quite positive.", "I see. Go on."]],
  [/^(?:no|nope)\b/, ["Why not?", "Are you saying no just to be negative?"]],
  [/\?$/, ["Why do you ask?", "What answer would please you most?"]],
  [/(?:)/, ["Please go on.", "I'm not sure I understand you fully.", "What does that suggest to you?", "Tell me more about that."]],
];

const mirror = (text) =>
  text.split(/\s+/).map((word) => (Object.hasOwn(MIRROR, word) ? MIRROR[word] : word)).join(" ");

/** Returns a reply function. Each rule works through its replies in turn. */
export function createEliza() {
  const used = RULES.map(() => 0);
  return (input) => {
    const said = String(input ?? "").slice(0, 500).toLowerCase().replaceAll("\u2019", "'").trim();
    if (!said) return "You're being quiet. What's on your mind?";
    const index = RULES.findIndex(([pattern]) => pattern.test(said));
    const [pattern, replies] = RULES[index];
    const rest = mirror((pattern.exec(said)[1] ?? "").replace(/[.!?,;].*$/, ""));
    return replies[used[index]++ % replies.length].replace("*", () => rest);
  };
}
