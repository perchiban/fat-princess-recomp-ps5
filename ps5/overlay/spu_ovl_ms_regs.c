/* Fat Princess MultiStream runtime DSP plugin overlays.
 *
 * The audio taskset (spu_0000, image 1) DMA-loads a 12 KB code bank into its
 * own local store at 0x36600 (MFC GET size 0x3000) and branches to plugin
 * bodies packed inside it.  Two bank layouts are used:
 *
 *   A: spu_0006 at +0x000, spu_0005 at +0x580
 *   B: spu_0004 at +0x000, spu_0001 at +0x500, spu_0003 at +0xF00
 *
 * Lift each plugin at its packed local-store address and register all bodies
 * of one layout under a single image id, so a single resident range at
 * 0x36600 resolves every branch inside the bank natively.
 */
#include "spu_context.h"
#include <stdint.h>

extern void spu_begin_image(int image_id);
extern void spu_overlay_register_sig_region(const uint8_t sig[16],
                                            uint32_t load_lsa, uint32_t span,
                                            int image_id);

extern void ovl_a0_spu_recomp_register(void);
extern void ovl_a1_spu_recomp_register(void);
extern void ovl_bpre_spu_recomp_register(void);
extern void ovl_b0_spu_recomp_register(void);
extern void ovl_b1_spu_recomp_register(void);

/* First 16 bytes of each 12 KB bank (the bytes a runtime GET lands). */
static const uint8_t k_sig_ms_a[16] = {
    0x43,0x97,0xAE,0x02,0x42,0xE1,0x82,0x82,0x42,0x38,0x0F,0x02,0x43,0xF7,0xA9,0x82
};
static const uint8_t k_sig_ms_b[16] = {
    0x42,0x3A,0x84,0x02,0x43,0x42,0x98,0x82,0x43,0x55,0x41,0x02,0x42,0x2E,0x23,0x82
};

__attribute__((constructor))
static void fp_ms_overlays_register(void)
{
    spu_begin_image(201);
    ovl_a0_spu_recomp_register();
    ovl_a1_spu_recomp_register();
    spu_overlay_register_sig_region(k_sig_ms_a, 0x36600, 0x3000, 201);

    spu_begin_image(202);
    ovl_bpre_spu_recomp_register();
    ovl_b0_spu_recomp_register();
    ovl_b1_spu_recomp_register();
    spu_overlay_register_sig_region(k_sig_ms_b, 0x36600, 0x3000, 202);

    spu_begin_image(0);
}
