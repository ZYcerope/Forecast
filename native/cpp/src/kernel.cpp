#include "timber/kernel.hpp"
#include <cmath>
#include <stdexcept>
namespace timber {
std::vector<Fold> folds(std::size_t rows,std::size_t n,std::size_t width,std::size_t gap,std::size_t min_train){
 if(n<2||width==0||n>rows/width)throw std::invalid_argument("invalid folds");
 auto first=rows-n*width;if(first<gap||first-gap<min_train)throw std::invalid_argument("insufficient rows");
 std::vector<Fold> out;for(std::size_t i=0;i<n;++i){auto s=first+i*width;out.push_back({i+1,s-gap,s,s+width});}return out;
}
Metrics metrics(const std::vector<double>& a,const std::vector<double>& p,double eps){
 if(a.empty()||a.size()!=p.size()||eps<0)throw std::invalid_argument("invalid metric input");
 double ae=0,se=0,pe=0;std::size_t used=0;
 for(std::size_t i=0;i<a.size();++i){if(!std::isfinite(a[i])||!std::isfinite(p[i]))throw std::invalid_argument("non-finite input");double e=a[i]-p[i];ae+=std::abs(e);se+=e*e;if(std::abs(a[i])>eps){pe+=std::abs(e/a[i]);++used;}}
 return {ae/a.size(),std::sqrt(se/a.size()),used?std::optional<double>(100*pe/used):std::nullopt,used};
}}
