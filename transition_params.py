
MJD_TRANSITION = 58307
n_panels = len(parameters) + 2  # +1 QPO (en üst) +1 radio (en alt)
fig, axes = plt.subplots(n_panels, 1, figsize=(14, n_panels * 3.5), sharex=True)


# --- QPO Paneli (en üst, axes[0]) ---
qpo_file = "/cdata1/senaozgur/nicer/MAXIJ1820p070/timing_results/commonfiles/MAXIJ1820_qpo_all.csv"
df_qpo = pd.read_csv(qpo_file)
df_qpo["mjd_mid"] = pd.to_numeric(df_qpo["mjd_mid"], errors="coerce")
df_qpo["broad_rms_0p1_30_full"] = pd.to_numeric(df_qpo["broad_rms_0p1_30_full"]*100, errors="coerce")
df_qpo = df_qpo.dropna(subset=["mjd_mid", "broad_rms_0p1_30_full"])
df_qpo["broad_rms_err_full"] = pd.to_numeric(df_qpo["broad_rms_err_full"], errors="coerce") * 100

ax_qpo = axes[0]
ax_qpo.errorbar(
    df_qpo["mjd_mid"]-MJD_TRANSITION,
    df_qpo["broad_rms_0p1_30_full"],
    yerr=df_qpo["broad_rms_err_full"],
    fmt="o",
    color="black",
    capsize=2,
    markersize=4,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=0.8,
    markeredgecolor="black",
    markeredgewidth=0.5
)

ax_qpo.set_ylabel("RMS amp. (%)")
for idx, param in enumerate(parameters):
    ax = axes[idx + 1]  # idx=0 QPO paneli için ayrıldı
    param_name = param["name"]

    if param_name in df_all.columns:

        for state in states:
            d = df_all[df_all["state"] == state].copy()

            if param_name in d.columns and not d.empty:
                
                
                    err_low_col = param_name + '_errlow' if param_name + '_errlow' in d.columns else None
                    err_high_col = param_name + '_errhigh' if param_name + '_errhigh' in d.columns else None

                    if err_low_col and err_high_col and param_name in d.columns:
                        try:
                            yerr_low = abs(d[param_name] - d[err_low_col])
                            yerr_high = abs(d[err_high_col] - d[param_name])

                            with np.errstate(divide='ignore', invalid='ignore'):
                                error_ratio = np.where(
                                    d[param_name] != 0,
                                    (yerr_low + yerr_high) / (2 * np.abs(d[param_name])),
                                    np.nan
                                )

                            valid_mask = ~np.isnan(error_ratio)
                            if valid_mask.any():
                                if param_name == 'nthComp.kT_e:':
                                    error_threshold = 5.0
                                else:
                                    error_threshold = 2.0

                                mask = valid_mask & (error_ratio < error_threshold)

                                if mask.any():
                                    ax.errorbar(
                                        d.loc[mask, "MJD"]-MJD_TRANSITION,
                                        d.loc[mask, param_name],
                                        yerr=[yerr_low[mask], yerr_high[mask]],
                                        fmt=state_markers[state],
                                        color=state_colors[state],
                                        capsize=2,
                                        label=state_labels[state] if idx == 0 else "",
                                        alpha=0.7,
                                        markersize=5,
                                        linewidth=0.8,
                                        elinewidth=0.8
                                    )
                        except:
                            ax.scatter(
                                d["MJD"]-MJD_TRANSITION,
                                d[param_name],
                                marker=state_markers[state],
                                color=state_colors[state],
                                s=40,
                                alpha=0.7,
                                label=state_labels[state] if idx == 0 else "",
                                edgecolors='black',
                                linewidth=0.5
                            )
                    else:
                        ax.scatter(
                            d["MJD"]-MJD_TRANSITION,
                            d[param_name],
                            marker=state_markers[state],
                            color=state_colors[state],
                            s=50,
                            alpha=0.7,
                            label=state_labels[state] if idx == 0 else "",
                            edgecolors='black',
                            linewidth=0.5
                        )

    ylabel = f"{param['label']}"
    if param["unit"]:
        ylabel += f"\n({param['unit']})"
    ax.set_ylabel(ylabel, fontsize=10)
    

    if idx == 0:
        ax.legend(fontsize=9, loc='upper right', ncol=2)  # ilk spectral param paneli

# Radio Flux Density — son panel
ax_radio = axes[len(parameters) + 1]

# Amila verisi
radio_file_amila = "/cdata1/senaozgur/nicer/MAXIJ1820p070/radio_data/amila_radioflux.txt"
df_amila = pd.read_csv(
    radio_file_amila,
    sep=",",
    names=["date_utc", "mjd", "flux_density", "flux_density_err"],
    skiprows=1
)
df_amila["mjd"] = pd.to_numeric(df_amila["mjd"], errors="coerce")
df_amila["flux_density"] = pd.to_numeric(df_amila["flux_density"], errors="coerce")
df_amila["flux_density_err"] = pd.to_numeric(df_amila["flux_density_err"], errors="coerce")
df_amila = df_amila.dropna()

ax_radio.errorbar(
    df_amila["mjd"]-MJD_TRANSITION,
    df_amila["flux_density"],
    yerr=df_amila["flux_density_err"],
    fmt='o',
    color='darkorange',
    capsize=2,
    markersize=5,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=0.8,
    markeredgecolor='black',
    markeredgewidth=0.5,
    label='Amila'
)





ax_radio.set_ylabel("Radio Flux Density\n(Jy)", fontsize=10)

ax_radio.legend(fontsize=9, loc='upper right')

axes[-1].set_xlabel("Time (Days from timing transition)", fontsize=11)

#for ax in axes:
   # ax.set_xlim(left=-100, right=100)
# Eski hali: left=58280, right=58320 (Boş görünme sebebi burası)
for ax in axes:
    ax.set_xlim(left=58280 - MJD_TRANSITION, right=58320 - MJD_TRANSITION)
    ax.axvline(0, color='black',  alpha=0.5) # Tam 0 noktasına çizgi ekler


# --- Panellere (a, b, c...) harf etiketleri ekleme ---
import string
# string.ascii_lowercase bize 'abcdefg...' dizisini verir
labels = string.ascii_lowercase[:n_panels] 

for i, ax in enumerate(axes):
    # transform=ax.transAxes sayesinde (0,0) sol alt, (1,1) sağ üst olur.
    # 0.95 x ekseninde sağa yakın, 0.90 y ekseninde üste yakın demektir.
    ax.text(0.95, 0.85, labels[i], 
            transform=ax.transAxes, 
            fontsize=14,  
            va='top', 
            ha='right',
            bbox=dict(facecolor='white', alpha=0.5, edgecolor='none')) # Okunabilirlik için hafif arka plan

plt.tight_layout()
# hspace=0 paneller arasındaki dikey boşluğu tamamen kapatır
fig.subplots_adjust(hspace=0)

plt.savefig(
    "spectral_parameters_all_states.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
