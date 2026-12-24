use rayon::prelude::*;
use thiserror::Error;
#[derive(Debug,Error,PartialEq)]
pub enum Error{#[error("invalid split")]Split,#[error("invalid metric inputs")]Metric,#[error("numeric arithmetic overflowed")]Overflow}
#[derive(Debug,Clone,PartialEq)]
pub struct Fold{pub number:usize,pub train_end:usize,pub test_start:usize,pub test_end:usize}
pub fn folds(rows:usize,splits:usize,width:usize,gap:usize,min_train:usize)->Result<Vec<Fold>,Error>{
 if splits<2||width==0||min_train==0{return Err(Error::Split)}
 let validation=splits.checked_mul(width).ok_or(Error::Split)?;
 let first=rows.checked_sub(validation).ok_or(Error::Split)?;
 if first<gap||first-gap<min_train{return Err(Error::Split)}
 (0..splits).map(|i|{
  let offset=i.checked_mul(width).ok_or(Error::Split)?;
  let start=first.checked_add(offset).ok_or(Error::Split)?;
  let end=start.checked_add(width).ok_or(Error::Split)?;
  let train_end=start.checked_sub(gap).ok_or(Error::Split)?;
  Ok(Fold{number:i.checked_add(1).ok_or(Error::Split)?,train_end,test_start:start,test_end:end})
 }).collect()
}
#[derive(Debug,Clone,PartialEq)]
pub struct Metrics{pub mae:f64,pub rmse:f64,pub mape_pct:Option<f64>,pub mape_rows:usize,pub wape_pct:Option<f64>,pub smape_pct:Option<f64>,pub smape_rows:usize}
pub fn metrics(actual:&[f64],predicted:&[f64],epsilon:f64)->Result<Metrics,Error>{
 if actual.is_empty()||actual.len()!=predicted.len()||!epsilon.is_finite()||epsilon<0.0||actual.iter().chain(predicted).any(|v|!v.is_finite()){return Err(Error::Metric)}
 let(a,s,p,pr,t,y,yr)=actual.par_iter().zip(predicted.par_iter()).map(|(truth,prediction)|{
  let error=truth-prediction;let ae=error.abs();let ay=truth.abs();let denom=ay+prediction.abs();
  (ae,error*error,if ay>epsilon{ae/ay}else{0.0},if ay>epsilon{1usize}else{0usize},ay,if denom>epsilon{2.0*ae/denom}else{0.0},if denom>epsilon{1usize}else{0usize})
 }).reduce(||(0.0,0.0,0.0,0usize,0.0,0.0,0usize),|l,r|(l.0+r.0,l.1+r.1,l.2+r.2,l.3+r.3,l.4+r.4,l.5+r.5,l.6+r.6));
 if !a.is_finite()||!s.is_finite()||!p.is_finite()||!t.is_finite()||!y.is_finite(){return Err(Error::Overflow)}
 let n=actual.len() as f64;let mae=a/n;let rmse=(s/n).sqrt();
 let mape_pct=(pr>0).then_some(100.0*p/pr as f64);
 let wape_pct=(t>epsilon).then_some(100.0*a/t);
 let smape_pct=(yr>0).then_some(100.0*y/yr as f64);
 if !mae.is_finite()||!rmse.is_finite()||mape_pct.is_some_and(|v|!v.is_finite())||wape_pct.is_some_and(|v|!v.is_finite())||smape_pct.is_some_and(|v|!v.is_finite()){return Err(Error::Overflow)}
 Ok(Metrics{mae,rmse,mape_pct,mape_rows:pr,wape_pct,smape_pct,smape_rows:yr})
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn chronological_boundaries(){let f=folds(2184,8,90,14,540).unwrap();assert_eq!(f.len(),8);assert_eq!(f[0].test_start-f[0].train_end,14);assert_eq!(f.last().unwrap().test_end,2184);}
 #[test]fn zero_denominators_are_missing(){let m=metrics(&[0.0,0.0],&[0.0,0.0],1e-8).unwrap();assert_eq!(m.mape_pct,None);assert_eq!(m.wape_pct,None);assert_eq!(m.smape_pct,None);}
 #[test]fn invalid_and_overflowing_values_fail(){assert_eq!(metrics(&[1.0],&[1.0],f64::NAN),Err(Error::Metric));assert_eq!(metrics(&[1e308],&[-1e308],1e-8),Err(Error::Overflow));}
}
