(() => {
  // WaaS job page is an Inertia app: all gate data lives in the [data-page] attribute.
  const el = document.querySelector('[data-page]');
  if (!el) return JSON.stringify({ok: false, why: 'no data-page'});
  const d = JSON.parse(el.getAttribute('data-page'));
  const p = d.props || {};
  const j = p.job || {};
  const c = p.company || {};
  const cf = p.companyFull || {};
  const pick = (o, keys) => { const r = {}; for (const k of keys) if (o && o[k] !== undefined && o[k] !== null) r[k] = o[k]; return r; };
  const cfJob = (cf.jobs || []).find(x => j.id && x.id === j.id) || {};
  return JSON.stringify({
    appliedJobIds: p.appliedJobIds,
    appliedToCompany: p.appliedToCompany,
    locationEligible: p.locationEligible,
    job: pick(j, ['id', 'title', 'salaryRange', 'equityRange', 'location', 'jobType', 'sponsorsVisa', 'minExperience']),
    pretty_updated_at: cfJob.pretty_updated_at,
    salary_min_max: [cf.pretty_salary_range, cfJob.salary_min, cfJob.salary_max],
    remote: cfJob.remote,
    locations: cfJob.locations,
    visa: cfJob.visa,
    customQuestions: (p.customQuestions || []).map(q => pick(q, ['id', 'question', 'type', 'required', 'options', 'choices'])),
    company: pick(c, ['name', 'slug', 'batch', 'location', 'teamSize', 'industry', 'url']),
    founders: (cf.founders || []).map(f => pick(f, ['first_name', 'last_name', 'full_name', 'title'])),
    hiring_manager: (cfJob.hiring_manager && pick(cfJob.hiring_manager, ['first_name', 'last_name'])) || null,
    profile_full_name: (p.profile && p.profile.full_name) || null,
    logged_in: !!(p.profile && p.profile.id)
  });
})()
