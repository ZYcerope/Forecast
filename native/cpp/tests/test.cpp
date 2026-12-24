#include "timber/kernel.hpp"
#include <cassert>
#include <cmath>
int main(){auto f=timber::folds(2184,8,90,14,540);assert(f.size()==8);assert(f[0].test_start-f[0].train_end==14);auto m=timber::metrics({10,20,0},{12,18,5});assert(std::abs(m.mae-3)<1e-9);assert(m.mape_rows==2);}
