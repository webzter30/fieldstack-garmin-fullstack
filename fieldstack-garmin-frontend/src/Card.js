
import './Card.css';
import { Link } from 'react-router-dom';
// may not need this elpic import
//import elfPic from './assets/images/elf_pic.jpg'
//function Card() {

    ///return(



      //  <div className="card">
        //    <img className="card-image" src={elfPic} alt= "The picture"></img>
        //    <h2 className="card-title"> My Stuff is here </h2> 
        //   <p className="card-text"> Even if I am grumpy </p>

      //  </div>


   // );



//}


function Card({ title, image, description, link }) {
  return (
    <Link to={link} className="card-link">
      <div className="card">
        <img src={image} alt={title} className="card-image" />
        <div className="card-content">
          <h3 className="card-title">{title}</h3>
          <p className="card-text">{description}</p>
        </div>
      </div>
    </Link>
  );
}

export default Card;



