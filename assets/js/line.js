// The production line on the front page. It waits for the visitor at the two steps a person owns.
(() => {
  const line = document.querySelector('.line');
  const press = document.querySelector('.press');
  const say = document.querySelector('.controls p');
  if (!line || !press || !say) return;
  const stations = [...line.querySelectorAll('.station')];
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const APPROVE = 1, BUILD = 2, CHECK = 3, REVIEW = 4, MERGE = 5;
  let waiting = 'approve';

  const show = (at, text, stop) => {
    line.style.setProperty('--at', at);
    stations.forEach((s, i) => {
      s.classList.toggle('is-on', i === at && !stop);
      s.classList.toggle('is-stop', i === at && !!stop);
    });
    say.textContent = text;
  };
  const wait = (name, label) => {
    waiting = name;
    press.textContent = label;
    press.removeAttribute('aria-disabled');
  };
  const start = () => {
    // Without this the ticket would also glide when a phone is turned.
    line.classList.remove('is-running');
    show(APPROVE, 'You are the person here. An agent wrote the spec, and nothing moves until you approve it.');
    wait('approve', 'Approve the spec');
  };
  const run = async () => {
    line.classList.add('is-running');
    const steps = calm.matches ? [] : [
      [BUILD, 'An agent builds it in its own copy of the code.'],
      [CHECK, 'A test fails. The change goes back.', true],
      [BUILD, 'A fresh agent fixes the cause.'],
      [CHECK, 'Every check is green.'],
      [REVIEW, 'An agent that didn\u2019t write the change reviews it.'],
    ];
    for (const step of steps) {
      show(...step);
      await new Promise((done) => setTimeout(done, 1700));
    }
    show(MERGE, calm.matches
      ? 'It failed a check once, was fixed and passed review. You decide whether it goes in.'
      : 'Reviewed and ready. You decide whether it goes in.');
    wait('merge', 'Merge the change');
  };

  press.addEventListener('click', () => {
    const step = waiting;
    if (!step) return;
    waiting = '';
    if (step === 'approve') {
      press.setAttribute('aria-disabled', 'true');
      press.textContent = 'Agents at work';
      run();
    } else if (step === 'merge') {
      line.classList.remove('is-running');
      show(MERGE, 'Merged. You made two decisions. Agents and tests did the rest.');
      wait('again', 'Run it again');
    } else {
      start();
    }
  });
  press.hidden = false;
  start();
})();
