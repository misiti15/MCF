# t1_settings (A13 test B1)
Educational only — not financial advice

Tables: differences.csv (the list), config_diff.csv (every differing key at the commit run), live_jobs.csv, polls_by_account_day.csv, after_halt.csv, after_latch.csv, results.json. Scripts: frozen_diff, jobs_cfg (writes live_jobs), full_cfg_diff, polls_n, after_halt, capture_after, job_logs. jobs_cfg and job_logs need S/t1s/jobs.json (GitHub run and job lists) and a blobless clone in S/t1s_git; both were removed after the run.
CSV files start with a comment line: read them with comment='#' (the scripts were run before that line was added).
