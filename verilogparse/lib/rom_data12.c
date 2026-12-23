# define PI 3.141592654

# include <stdio.h>
# include <math.h>

#define x1_max 16.0
#define x2_max 16.0
#define x3_max 16.0

#define SIN_MAX x1_max * x2_max * x3_max / 2.0 - 1.0
#define SIN16_MAX = 32760
double sin_max = SIN16_MAX;

int int_max = (int) SIN_MAX;

unsigned rom0Vals[256];
unsigned rom1Vals[256];

unsigned rom0Vals_[256];
unsigned rom1Vals_[256];

double idealSin(int ijk) {
    int i, j, k;
    i = (0xf00 & ijk)>>8;
    j = (0x0f0 & ijk)>>4;
    k = 0x00f & ijk;
    double ph = PI * ((double) i + ((double) j + (double) k / x3_max)
                 / x2_max) / (2.0 * x1_max);
    double sn = sin(ph) * sin_max;
    return (sn);
}

unsigned apprxSin(int i, int j, int k) {
    int indx1, indx2;
    unsigned sn;
    indx1 = i*16 + j;
    indx2 = i*16 + k;
    sn = rom0Vals[indx1] + rom1Vals[indx2];
    return (sn);
}

int main()
    {
    extern double sin(), cos();
    double arg, var1, var2, sin0, sin1, sin2;
    double arg1, arg2, arg3, arg4;
    double err, pos_err, neg_err, local_max, local_min, index;
    double sinIdl[4096], sinApprx[4096], sinErr[4096];
    FILE *fp0, *fp1, *fp2;
    int i, j, k, sum1, sum2, sum2Idl, nmb_rom0, nmb_rom1, a;
    int indx, indx0, indx1, indx2, indx3;
    double err3[16], err3_avg, err_avg;

    fp0 = fopen("rom16.mem","w");
    fp1 = fopen("rom1_16.mem","w");

    nmb_rom0 = (int) (x1_max * x2_max);
    nmb_rom1 = (int) (x1_max * x3_max);

    // fprintf(fp0, "%u\n", nmb_rom0);
    // fprintf(fp1, "%u\n", nmb_rom1);

    for (i = 0; i < (int) x1_max; i++)
        {
        for (j = 0; j < (int) x2_max; j++)
                {
                arg = (double) j / x2_max + (double) i;
                arg = PI * arg / ( 2.0 * x1_max);

                sum1 = (int) (sin_max * sin(arg));
                fprintf(fp0, "%04x\n", sum1);
                indx = i*16 + j;
                rom0Vals[indx] = sum1;
                }
        }

    for (i = 0; i < (int) x1_max; i++)
        {

        var1 = x2_max - 1.0;
        j = (int) var1;
        local_max = 0.0;
        local_min = 0.0;
        j = 8;
        err3_avg = 0.0;
        for (k = 0; k < (int) x3_max; k++)
            {
            arg1 = (double) j / x2_max + (double) i;
            arg2 = PI * arg1 / ( 2.0 * x1_max);
            sum1 = (int) (sin_max * sin(arg2));

            var1 = cos(PI * ((int) i) / (2.0 * x1_max));

            arg3 = PI * ((int) k) / (2.0 * x1_max * x2_max * x3_max);
            var2 = sin(arg3);

            sum2Idl = (int) (sin_max * var1 * var2);

            arg4 = PI * ((double) i + ((double) j + (double) k / x3_max)
                         / x2_max) / (2.0 * x1_max);
            sin1 = sin(arg4) * sin_max;

            sum2 = (int) (sin1 - sum1 + 0.5);
            sin2 = sum1 + sum2;
            err = sin2 - sin1;
            if (sin2 > int_max)
                {
                a = 1;
                sum2--;
                sin2 = sum1 + sum2;
                err = sin2 - sin1;
                printf("L78: sum1: %u, sum2: %u, sum1 + sum2: %u\n", sum1, sum2, sum1 + sum2);
                }
            if (err <= -1.0 && sum2 > 0)
                {
                a = 1;
                sum2++;
                sin2 = sum1 + sum2;
                err = sin2 - sin1;
                printf("L86: sum1: %u, sum2: %u, sum1 + sum2: %u\n", sum1, sum2, sum1 + sum2);
                }
            if (err >= 1.0 && sum2 < x3_max)
                {
                a = 1;
                sum2--;
                sin2 = sum1 + sum2;
                err = sin1 - sin2;
                printf("L94: sum1: %u, sum2: %u, sum1 + sum2: %u\n", sum1, sum2, sum1 + sum2);
                }
            err3[k] = err;
            err3_avg = err3_avg/16.0 + err;

            if (err > local_max) local_max = err;
            if (err < local_min) local_min = err;
            printf("i: %d, j: %d, k: %d sin1: %.2f, sin2: %.2f, err: %.2f, local_max: %.2f, local_min: %.2f, err3_avg: %.2f\n",
                i, j, k, sin1, sin2, err, local_max, local_min, err3_avg);

            // fprintf(fp1, "%u\n", sum2);
            indx = i*16 + k;
            rom1Vals[indx] = sum2;
            a = 0;

            }
        }

    for (indx2 = 0; indx2 < 256; indx2++) {
        i = indx2 & 0xf0;
        err_avg = 0.0;
        local_max = 0.0;
        local_min = 0.0;
        i = (indx2 & 0xf0)>>4;
        k = indx2 & 0xf;
        for (j=0; j<16; j++){
            indx1 = (indx2 & 0xf0) + j;
            indx0 = indx1*16 + k;
            sinApprx[indx0] = apprxSin(i,j,k);
            sinIdl[indx0] = idealSin(indx0);
            err = (double) sinApprx[indx0] - sinIdl[indx0];
            err_avg += err/16.0;
            if (err > local_max) local_max = err;
            if (err < local_min) local_min = err;
            printf("indx0: %u, i: %u, j: %u, k: %u, err: %.2f, local_max: %.2f, local_min: %.2f\n",
                indx0, i, j, k, err, local_max, local_min);
            a = 0;
        }
        if ((local_max >= 1.0) && local_min > -0.4) rom1Vals[indx2]--;
        if ((local_min <= -1.0) && local_max < 0.4) rom1Vals[indx2]++;
        printf("indx0: %u, err_avg: %.2f\n", indx0, err_avg);
        a = 0;
    }

    for (indx2 = 0; indx2 < 256; indx2++) {
        fprintf(fp1, "%01x\n", rom1Vals[indx2]);
    }
    fclose(fp0);
    fclose(fp1);

    fp0 = fopen("rom0.mem","r");
    fp1 = fopen("rom1.mem","r");
    // int nmb0 = fscanf(fp0, "%u\n", &nmb_rom0);
    // int nmb1 = fscanf(fp1, "%u\n", &nmb_rom0);
    fp2 = fopen("sinVals.dat", "w");

    for (i = 0; i < 256; i++) {
        fscanf(fp0,"%x\n", &rom0Vals[i]);
        fscanf(fp1,"%x\n", &rom1Vals[i]);
    }

    pos_err = 0.0;
    neg_err = 0.0;

    for (i = 0; i < 4096; i++) {
        indx1 = (i & 0xFF0) /16;
        indx2 = (i & 0xF00) /16 + (i & 0XF);
        indx3 = indx1 + indx2;
        arg1 = (PI/2.0) * (double) (i) / 4096.0;
        sin1 = sin(arg1) * sin_max;

        sin2 = rom0Vals[indx1] + rom1Vals[indx2];
        err = sin2 - sin1;
        if (err > pos_err) pos_err = err;
        if (err < neg_err) neg_err = err;

        sin0 = idealSin(i);
        sinIdl[i] = sin1;
        sinApprx[i] = sin2;
        sinErr[i] = err;

        printf("i: %d, indx1: %d, indx2: %d, sin1: %f, sin2: %f, err: %f, pos_err: %f, neg_err: %f\n",
            i, indx1, indx2, sin1, sin2, err, pos_err, neg_err);

        fprintf(fp2, "%.4f, %.4f, %.4f\n", sin1, sin2, err);
        a=1;
    }


    printf("pos_err: %f, neg_err: %f\n", pos_err, neg_err);
    double idl = idealSin(3807);
    a = 0;
    }


