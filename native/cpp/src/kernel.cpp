#include "timber/kernel.hpp"
#include <cmath>
#include <stdexcept>
namespace timber {
std::vector<Fold> folds(std::size_t rows,std::size_t count,std::size_t width,std::size_t gap,std::size_t min_train){
 if(count<2||width==0||min_train==0||count>rows/width) throw std::invalid_argument("invalid fold configuration");
 const auto validation_rows=count*width,first=rows-validation_rows;
 if(first<gap||first-gap<min_train) throw std::invalid_argument("insufficient training observations");
 std::vector<Fold> result;result.reserve(count);
 for(std::size_t i=0;i<count;++i){
  const auto start=first+i*width,end=start+width;
  if(end<start||start<gap) throw std::overflow_error("fold boundary overflowed");
  result.push_back({i+1,start-gap,start,end});
 }
 return result;
}
Metrics metrics(const std::vector<double>& actual,const std::vector<double>& predicted,double epsilon){
 if(actual.empty()||actual.size()!=predicted.size()||!std::isfinite(epsilon)||epsilon<0.0)
  throw std::invalid_argument("invalid metric input");
 double abs_sum=0,sq_sum=0,pct_sum=0,actual_sum=0,sym_sum=0;
 std::size_t mape_rows=0,smape_rows=0;
 for(std::size_t i=0;i<actual.size();++i){
  const double y=actual[i],p=predicted[i];
  if(!std::isfinite(y)||!std::isfinite(p)) throw std::invalid_argument("non-finite metric input");
  const double error=p-y;
  if(!std::isfinite(error)) throw std::overflow_error("metric difference overflowed");
  const double ae=std::abs(error),ay=std::abs(y),denom=ay+std::abs(p);
  if(!std::isfinite(denom)) throw std::overflow_error("percentage denominator overflowed");
  abs_sum+=ae;sq_sum+=error*error;actual_sum+=ay;
  if(!std::isfinite(abs_sum)||!std::isfinite(sq_sum)||!std::isfinite(actual_sum))
   throw std::overflow_error("metric accumulation overflowed");
  if(ay>epsilon){pct_sum+=ae/ay;++mape_rows;}
  if(denom>epsilon){sym_sum+=2.0*ae/denom;++smape_rows;}
  if(!std::isfinite(pct_sum)||!std::isfinite(sym_sum))
   throw std::overflow_error("percentage accumulation overflowed");
 }
 const double n=static_cast<double>(actual.size()),mae=abs_sum/n,rmse=std::sqrt(sq_sum/n);
 const std::optional<double> mape=mape_rows?std::optional<double>(100*pct_sum/static_cast<double>(mape_rows)):std::nullopt;
 const std::optional<double> wape=actual_sum>epsilon?std::optional<double>(100*abs_sum/actual_sum):std::nullopt;
 const std::optional<double> smape=smape_rows?std::optional<double>(100*sym_sum/static_cast<double>(smape_rows)):std::nullopt;
 if(!std::isfinite(mae)||!std::isfinite(rmse)||(mape&&!std::isfinite(*mape))||(wape&&!std::isfinite(*wape))||(smape&&!std::isfinite(*smape)))
  throw std::overflow_error("metric result overflowed");
 return {mae,rmse,mape,mape_rows,wape,smape,smape_rows};
}
}
