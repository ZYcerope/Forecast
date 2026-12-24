use rayon::prelude::*;
use thiserror::Error;
#[derive(Debug,Error,PartialEq)]
pub enum Error { #[error("invalid split")] Split, #[error("invalid metric inputs")] Metric }
#[derive(Debug,Clone,PartialEq)]
pub struct Fold { pub number:usize,pub train_end:usize,pub test_start:usize,pub test_end:usize }
pub fn folds(rows:usize,splits:usize,width:usize,gap:usize,min_train:usize)->Result<Vec<Fold>,Error>{
 if splits<2||width==0||min_train==0{return Err(Error::Split)}
 let first=rows.checked_sub(splits.checked_mul(width).ok_or(Error::Split)?).ok_or(Error::Split)?;
 if first<gap||first-gap<min_train{return Err(Error::Split)}
 Ok((0..splits).map(|i|{let start=first+i*width;Fold{number:i+1,train_end:start-gap,test_start:start,test_end:start+width}}).collect())
}
#[derive(Debug,Clone,PartialEq)]
pub struct Metrics{pub mae:f64,pub rmse:f64,pub mape_pct:Option<f64>,pub mape_rows:usize}
pub fn metrics(a:&[f64],p:&[f64],eps:f64)->Result<Metrics,Error>{
 if a.is_empty()||a.len()!=p.len()||eps<0.0||a.iter().chain(p).any(|v|!v.is_finite()){return Err(Error::Metric)}
 let (abs,sq,ape,n)=a.par_iter().zip(p.par_iter()).map(|(x,y)|{let e=x-y;(e.abs(),e*e,if x.abs()>eps{(e/x).abs()}else{0.0},usize::from(x.abs()>eps))}).reduce(||(0.,0.,0.,0),|(a,b,c,d),(e,f,g,h)|(a+e,b+f,c+g,d+h));
 let len=a.len() as f64;Ok(Metrics{mae:abs/len,rmse:(sq/len).sqrt(),mape_pct:if n>0{Some(100.0*ape/n as f64)}else{None},mape_rows:n})
}
#[cfg(test)] mod tests{use super::*;#[test]fn fold_gap(){let f=folds(2184,8,90,14,540).unwrap();assert_eq!(f.len(),8);assert_eq!(f[0].test_start-f[0].train_end,14);}#[test]fn metric_values(){let m=metrics(&[10.,20.,0.],&[12.,18.,5.],1e-8).unwrap();assert!((m.mae-3.).abs()<1e-9);assert_eq!(m.mape_rows,2);}}
