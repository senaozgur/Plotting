MJD_TRANSITION = 58307
n_panels = len(parameters) + 2
fig, axes = plt.subplots(n_panels, 1, figsize=(14, n_panels * 3.5), sharex=True)

# --- QPO Paneli (en üst, axes[0]) ---
ax_qpo = axes[0]

qpo_state_files = {
    "hard":  "/cdata1/senaozgur/nicer/MAXIJ1820p070/timing_results/commonfiles/MAXIJ1820_qpo_hard.csv",
    "hims":  "/cdata1/senaozgur/nicer/MAXIJ1820p070/timing_results/commonfiles/MAXIJ1820_qpo_hims2.csv",
    "soft":  "/cdata1/senaozgur/nicer/MAXIJ1820p070/timing_results/commonfiles/MAXIJ1820_qpo_soft2.csv",
}

for state, fpath in qpo_state_files.items():
    df_q = pd.read_csv(fpath)
    df_q["mjd_mid"]               = pd.to_numeric(df_q["mjd_mid"], errors="coerce")
    df_q["broad_rms_0p1_30_full"] = pd.to_numeric(df_q["broad_rms_0p1_30_full"], errors="coerce") * 100
    df_q["broad_rms_err_full"]    = pd.to_numeric(df_q["broad_rms_err_full"], errors="coerce") * 100
    df_q = df_q.dropna(subset=["mjd_mid", "broad_rms_0p1_30_full"])

    ax_qpo.errorbar(
        df_q["mjd_mid"] - MJD_TRANSITION,
        df_q["broad_rms_0p1_30_full"],
        yerr=df_q["broad_rms_err_full"],
        fmt=state_markers[state],
        color=state_colors[state],
        capsize=2,
        markersize=8,
        linewidth=0.8,
        elinewidth=0.8,
        alpha=1,
        label=state_labels[state]
    )

ax_qpo.set_ylabel(r"$\rm rms~amp.~(\%)$", fontsize=16)


# --- Spectral Parameter Panelleri ---
for idx, param in enumerate(parameters):
    ax = axes[idx + 1]
    param_name = param["name"]

    if param_name in df_all.columns:
        for state in states:
            d = df_all[df_all["state"] == state].copy()

            if param_name in d.columns and not d.empty:

                # Tin paneli için triangle, diğerleri state_markers
                marker = '^' if param_name == 'Tin_(keV)' else state_markers[state]

                err_low_col  = param_name + '_errlow'  if param_name + '_errlow'  in d.columns else None
                err_high_col = param_name + '_errhigh' if param_name + '_errhigh' in d.columns else None

                if err_low_col and err_high_col and param_name in d.columns:
                    try:
                        yerr_low  = abs(d[param_name] - d[err_low_col])
                        yerr_high = abs(d[err_high_col] - d[param_name])

                        with np.errstate(divide='ignore', invalid='ignore'):
                            error_ratio = np.where(
                                d[param_name] != 0,
                                (yerr_low + yerr_high) / (2 * np.abs(d[param_name])),
                                np.nan
                            )

                        valid_mask = ~np.isnan(error_ratio)
                        if valid_mask.any():
                            error_threshold = 5.0 if param_name == 'nthComp.kT_e:' else 2.0
                            mask = valid_mask & (error_ratio < error_threshold)

                            if mask.any():
                                ax.errorbar(
                                    d.loc[mask, "MJD"] - MJD_TRANSITION,
                                    d.loc[mask, param_name],
                                    yerr=[yerr_low[mask], yerr_high[mask]],
                                    fmt=marker,
                                    color=state_colors[state],
                                     markerfacecolor='none' if marker == '^' else state_colors[state],
                                    markeredgecolor=state_colors[state],
                                    markeredgewidth=1.5,
                                    capsize=2,
                                    label=state_labels[state] if idx == 0 else "",
                                    alpha=1,
                                    markersize=8,
                                    linewidth=0.8,
                                    elinewidth=0.8
                                )
                    except:
                        ax.scatter(
                            d["MJD"] - MJD_TRANSITION,
                            d[param_name],
                            marker=marker,
                            color=state_colors[state],
                            s=40,
                            alpha=1,
                            label=state_labels[state] if idx == 0 else "",
                            edgecolors='black',
                            linewidth=0.5
                        )
                else:
                    ax.scatter(
                        d["MJD"] - MJD_TRANSITION,
                        d[param_name],
                        marker=marker,
                        color=state_colors[state],
                        s=50,
                        alpha=1,
                        label=state_labels[state] if idx == 0 else "",
                        edgecolors='black',
                        linewidth=0.5
                    )

    ylabel = f"{param['label']}"
    if param["unit"]:
        ylabel += f"\n({param['unit']})"
    ax.set_ylabel(ylabel, fontsize=16)

   # if idx == 0:
      #  ax.legend(fontsize=9, loc='upper right', ncol=2)

# --- Radio Paneli (en alt) ---
ax_radio = axes[len(parameters) + 1]

radio_file_amila = "/cdata1/senaozgur/nicer/MAXIJ1820p070/radio_data/amila_radioflux.txt"
df_amila = pd.read_csv(
    radio_file_amila,
    sep=",",
    names=["date_utc", "mjd", "flux_density", "flux_density_err"],
    skiprows=1
)
df_amila["mjd"]             = pd.to_numeric(df_amila["mjd"], errors="coerce")
df_amila["flux_density"]    = pd.to_numeric(df_amila["flux_density"] * 1000, errors="coerce")
df_amila["flux_density_err"]= pd.to_numeric(df_amila["flux_density_err"] * 1000, errors="coerce")
df_amila = df_amila.dropna()

ax_radio.errorbar(
    df_amila["mjd"] - MJD_TRANSITION,
    df_amila["flux_density"],
    yerr=df_amila["flux_density_err"],
    fmt='o',
    color='#C45A0A',
    capsize=2,
    markersize=8,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=1,
    label='Radio'
)

radio_file_k = "/cdata1/senaozgur/nicer/MAXIJ1820p070/optic_data/K_MAXIJ1820_mJy.txt"
df_k = pd.read_csv(
    radio_file_k,
    sep=",",
    names=["mjd", "flux_density", "flux_density_err"],
    skiprows=1
)
df_k["mjd"]              = pd.to_numeric(df_k["mjd"], errors="coerce")
df_k["flux_density"]     = pd.to_numeric(df_k["flux_density"], errors="coerce")
df_k["flux_density_err"] = pd.to_numeric(df_k["flux_density_err"], errors="coerce")
df_k = df_k.dropna()

ax_radio.errorbar(
    df_k["mjd"] - MJD_TRANSITION,
    df_k["flux_density"],
    yerr=df_k["flux_density_err"],
    fmt='o',
    color='steelblue',
    capsize=2,
    markersize=8,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=1,
    label='K-band NIR'
)

ax_radio.set_ylabel("NIR & Radio Flux", fontsize=16)

axes[-1].set_xlabel("Time (Days from timing transition)", fontsize=15)

# --- x limitleri ve geçiş çizgisi ---
for ax in axes:
    ax.set_xlim(left=58280 - MJD_TRANSITION, right=58320 - MJD_TRANSITION)
    ax.axvline(0, color='black', alpha=0.5)

# --- Panel harf etiketleri ---
import string
labels = string.ascii_lowercase[:n_panels]

for i, ax in enumerate(axes):
    ax.text(0.95, 0.85, labels[i],
            transform=ax.transAxes,
            fontsize=14,
            va='top',
            ha='right',
            bbox=dict(facecolor='white', alpha=0.5, edgecolor='none'))

# --- Tick ayarları ---
from matplotlib.ticker import AutoMinorLocator

for ax in axes:
    ax.yaxis.set_ticks_position('both')
    ax.xaxis.set_ticks_position('both')
    ax.tick_params(axis='both', which='major', direction='in',
                   left=True, right=True, top=True, bottom=True,
                   length=6, width=1.5,labelsize=14)
    ax.tick_params(axis='both', which='minor', direction='in',
                   left=True, right=True, top=True, bottom=True,
                   length=3, width=1.0,labelsize=14)
    ax.yaxis.set_minor_locator(AutoMinorLocator())
    ax.xaxis.set_minor_locator(AutoMinorLocator())

plt.tight_layout()
fig.subplots_adjust(hspace=0)

plt.savefig(
    "spectral_parameters_all_states.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
